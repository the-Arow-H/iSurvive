"""Offline tests for scripts/verify_dual_host_parity.py and push-tag-dual-host.sh.

Stdlib only. No network: remotes are local bare repos.
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
SH = SCRIPTS / "push-tag-dual-host.sh"

_spec = importlib.util.spec_from_file_location(
    "verify_dual_host_parity", SCRIPTS / "verify_dual_host_parity.py")
vdp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(vdp)

A = "a" * 40
B = "b" * 40
C = "c" * 40
D = "d" * 40


def ls(*pairs):
    return "".join("%s\t%s\n" % (sha, ref) for sha, ref in pairs)


def run_main(args, outputs):
    """Run main() with fake ls-remote outputs (url -> text or Exception)."""
    def fake(url):
        out = outputs[url]
        if isinstance(out, Exception):
            raise out
        return out
    argv = ["--github-url", "gh", "--origin-url", "or"] + args
    buf, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(err):
        code = vdp.main(argv, fetch=fake)
    return code, buf.getvalue(), err.getvalue()


class ParseTests(unittest.TestCase):
    def test_parse_heads_and_tags(self):
        refs = vdp.parse_ls_remote(ls((A, "refs/heads/main"), (B, "refs/tags/v1")))
        self.assertEqual(refs, {"heads": {"main": A}, "tags": {"v1": B}})

    def test_annotated_tag_uses_peeled_commit(self):
        refs = vdp.parse_ls_remote(ls((A, "refs/tags/v1"), (B, "refs/tags/v1^{}")))
        self.assertEqual(refs["tags"], {"v1": B})

    def test_empty_output_is_empty_refs(self):
        self.assertEqual(vdp.parse_ls_remote(""), {"heads": {}, "tags": {}})

    def test_garbage_raises(self):
        with self.assertRaises(vdp.ParityError):
            vdp.parse_ls_remote("fatal: not a repo\n")


class CompareTests(unittest.TestCase):
    def refs(self, *pairs):
        return vdp.parse_ls_remote(ls(*pairs))

    def test_exact_match(self):
        r = self.refs((A, "refs/heads/main"), (B, "refs/tags/v1"))
        rep = vdp.compare_refs(r, r, "main", True)
        self.assertEqual(rep["status"], "parity")
        self.assertEqual(vdp.exit_code(rep), 0)

    def test_branch_sha_drift(self):
        rep = vdp.compare_refs(self.refs((A, "refs/heads/main")),
                               self.refs((B, "refs/heads/main")))
        self.assertEqual(rep["status"], "drift")
        self.assertEqual(vdp.exit_code(rep), 1)
        self.assertFalse(rep["branch"]["match"])

    def test_missing_tag_on_origin(self):
        gh = self.refs((A, "refs/heads/main"), (B, "refs/tags/v1"))
        org = self.refs((A, "refs/heads/main"))
        rep = vdp.compare_refs(gh, org, "main", True)
        self.assertEqual(rep["tags"]["missing_on_origin"], ["v1"])
        self.assertEqual(vdp.exit_code(rep), 1)

    def test_extra_tag_on_origin(self):
        gh = self.refs((A, "refs/heads/main"))
        org = self.refs((A, "refs/heads/main"), (B, "refs/tags/v9"))
        rep = vdp.compare_refs(gh, org, "main", True)
        self.assertEqual(rep["tags"]["extra_on_origin"], ["v9"])
        self.assertEqual(vdp.exit_code(rep), 1)

    def test_tag_pointing_elsewhere(self):
        gh = self.refs((A, "refs/heads/main"), (B, "refs/tags/v1"))
        org = self.refs((A, "refs/heads/main"), (C, "refs/tags/v1"))
        rep = vdp.compare_refs(gh, org, "main", True)
        self.assertEqual(rep["tags"]["mismatched"], ["v1"])

    def test_tags_ignored_without_flag(self):
        gh = self.refs((A, "refs/heads/main"), (B, "refs/tags/v1"))
        org = self.refs((A, "refs/heads/main"))
        rep = vdp.compare_refs(gh, org, "main", False)
        self.assertEqual(rep["status"], "parity")
        self.assertNotIn("tags", rep)

    def test_branch_missing_on_origin_is_drift(self):
        rep = vdp.compare_refs(self.refs((A, "refs/heads/main")), self.refs())
        self.assertEqual(rep["status"], "drift")

    def test_branch_missing_everywhere_is_error(self):
        rep = vdp.compare_refs(self.refs(), self.refs())
        self.assertEqual(vdp.exit_code(rep), 2)


class MainTests(unittest.TestCase):
    OK = ls((A, "refs/heads/main"), (B, "refs/tags/v1"))

    def test_exit_0_on_parity(self):
        code, out, _ = run_main(["--check-tags"], {"gh": self.OK, "or": self.OK})
        self.assertEqual(code, 0)
        self.assertIn("RESULT: PARITY", out)

    def test_exit_1_on_drift(self):
        code, _, _ = run_main([], {"gh": self.OK, "or": ls((D, "refs/heads/main"))})
        self.assertEqual(code, 1)

    def test_exit_2_when_unreachable(self):
        err = vdp.ParityError("ls-remote exit 128 for or")
        code, _, stderr = run_main([], {"gh": self.OK, "or": err})
        self.assertEqual(code, 2)
        self.assertIn("exit 128", stderr)

    def test_exit_2_when_both_empty(self):
        code, _, _ = run_main([], {"gh": "", "or": ""})
        self.assertEqual(code, 2)

    def test_exit_1_when_origin_empty(self):
        code, _, _ = run_main([], {"gh": self.OK, "or": ""})
        self.assertEqual(code, 1)

    def test_json_output(self):
        code, out, _ = run_main(["--json", "--check-tags"],
                                {"gh": self.OK, "or": ls((A, "refs/heads/main"))})
        data = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual(data["status"], "drift")
        self.assertEqual(data["tags"]["missing_on_origin"], ["v1"])
        self.assertEqual(data["branch"]["github"], A)

    def test_json_error_output(self):
        code, out, _ = run_main(["--json"], {"gh": "", "or": vdp.ParityError("boom")})
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(out)["status"], "error")

    def test_credentials_redacted(self):
        self.assertEqual(vdp.redact_url("https://user:tok@host.example/r.git"),
                         "https://host.example/r.git")
        self.assertEqual(vdp.redact_url("/tmp/local.git"), "/tmp/local.git")


@unittest.skipUnless(shutil.which("bash"), "bash not available")
class ShellStaticTests(unittest.TestCase):
    def setUp(self):
        self.text = SH.read_text()
        self.push_lines = [l for l in self.text.splitlines()
                           if re.search(r"\bgit push\b", l) and not l.lstrip().startswith("#")]

    def test_bash_syntax(self):
        subprocess.run(["bash", "-n", str(SH)], check=True)

    def test_strict_mode(self):
        self.assertIn("set -euo pipefail", self.text)

    def test_remote_convention(self):
        self.assertIn('GITHUB_REMOTE="${GITHUB_REMOTE:-github}"', self.text)
        self.assertIn('ORIGIN_REMOTE="${ORIGIN_REMOTE:-origin}"', self.text)
        self.assertNotIn("origin-host", self.text)

    def test_pushes_to_both_remotes_never_bare_origin(self):
        self.assertEqual(len(self.push_lines), 2)
        self.assertTrue(any("$GITHUB_REMOTE" in l for l in self.push_lines))
        self.assertTrue(any("$ORIGIN_REMOTE" in l for l in self.push_lines))
        for l in self.push_lines:
            self.assertNotRegex(l, r"git push (origin|github)\b")

    def test_no_force_flags(self):
        for l in self.push_lines:
            self.assertNotRegex(l, r"--force|--mirror|--delete|(^|\s)-f(\s|$)|\s\+")

    def test_supports_dry_run(self):
        self.assertIn("--dry-run", self.text)


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid",
                           "-c", "commit.gpgsign=false", "-c", "tag.gpgsign=false", *args],
                          cwd=cwd, check=True, capture_output=True, text=True).stdout


@unittest.skipUnless(shutil.which("bash") and shutil.which("git"), "bash/git not available")
class ShellBehaviourTests(unittest.TestCase):
    """Run the script against two local bare repos (no network)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.work = os.path.join(self.tmp, "work")
        os.mkdir(self.work)
        git(self.work, "init", "-q", "-b", "main")
        Path(self.work, "f").write_text("x")
        git(self.work, "add", "f")
        git(self.work, "commit", "-q", "-m", "init")
        for name in ("gh.git", "or.git"):
            git(self.tmp, "init", "-q", "--bare", name)
        git(self.work, "remote", "add", "github", os.path.join(self.tmp, "gh.git"))
        git(self.work, "remote", "add", "origin", os.path.join(self.tmp, "or.git"))

    def script(self, *args):
        env = dict(os.environ, GIT_TERMINAL_PROMPT="0",
                   GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                   GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")
        return subprocess.run(["bash", str(SH), *args], cwd=self.work, env=env,
                              capture_output=True, text=True)

    def tags(self, bare):
        return git(self.work, "ls-remote", "--tags", os.path.join(self.tmp, bare)).strip()

    def test_no_args_exits_2(self):
        self.assertEqual(self.script().returncode, 2)

    def test_unknown_option_exits_2(self):
        self.assertEqual(self.script("--force", "v1").returncode, 2)

    def test_refuses_when_hosts_drift(self):
        git(self.work, "push", "-q", "github", "main")  # origin still empty
        res = self.script("v0.1.0")
        self.assertEqual(res.returncode, 1)
        self.assertEqual(git(self.work, "tag", "-l").strip(), "")

    def test_dry_run_changes_nothing(self):
        git(self.work, "push", "-q", "github", "main")
        git(self.work, "push", "-q", "origin", "main")
        res = self.script("--dry-run", "v0.1.0")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("[dry-run]", res.stdout)
        self.assertEqual(git(self.work, "tag", "-l").strip(), "")
        self.assertEqual(self.tags("gh.git"), "")
        self.assertEqual(self.tags("or.git"), "")

    def test_real_run_tags_both_hosts(self):
        git(self.work, "push", "-q", "github", "main")
        git(self.work, "push", "-q", "origin", "main")
        res = self.script("v0.1.0")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("refs/tags/v0.1.0", self.tags("gh.git"))
        self.assertIn("refs/tags/v0.1.0", self.tags("or.git"))
        self.assertIn("RESULT: PARITY", res.stdout)


if __name__ == "__main__":
    unittest.main()
