"""Launch-readiness preflight for the stamped kit storefront.

Pure stdlib. Reuses ``isurvive.kit_pricing`` for plain floors, Stripe
fee-inclusive ceil floors, estimated fee, and net margin. Does not call
Stripe and does not read secrets from the environment.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from isurvive.catalog import ROOT
from isurvive.kit_pricing import (
    cents_to_dollars,
    clears_min_margin,
    fee_inclusive_floor_cents,
    net_contribution_cents,
    net_margin_ratio,
    plain_floor_cents,
    stripe_fee_cents,
)

DEFAULT_CATALOG = Path("docs/kit/catalog.json")
DEFAULT_KIT_HTML = Path("docs/kit/kit.html")
DEFAULT_INDEX_HTML = Path("docs/index.html")

HERO_SKU = "ISV-PD-PANEL"
DISCLAIMER = "NOT MEDICAL ADVICE"

SECRET_PREFIXES = (
    "sk_live_",
    "rk_live_",
    "sk_test_",
    "rk_test_",
    "whsec_",
    "pk_live_",
)

EXTERNAL_RESOURCE_TAGS = frozenset(
    {"script", "link", "img", "iframe", "video", "audio", "source"}
)
LINK_ATTRS = ("href", "src")
STRIPE_URL_RE = re.compile(
    r"""(?i)(?:https?://|//)(?:buy|checkout)\.stripe\.com/[^\s"'<>]*"""
)
EXTERNAL_URL_RE = re.compile(r"""(?i)^(?:https?:)?//""")


@dataclass(frozen=True)
class CheckLine:
    name: str
    passed: bool
    detail: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "pass": self.passed,
            "result": "PASS" if self.passed else "FAIL",
            "detail": self.detail,
        }


@dataclass
class KitCheckResult:
    checks: list[CheckLine] = field(default_factory=list)
    hero: dict[str, Any] = field(default_factory=dict)
    allow_test_url: bool = False

    @property
    def passed(self) -> bool:
        return bool(self.checks) and all(item.passed for item in self.checks)

    def add(self, name: str, passed: bool, detail: str) -> None:
        self.checks.append(CheckLine(name=name, passed=passed, detail=detail))

    def as_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "pass": self.passed,
            "result": "PASS" if self.passed else "FAIL",
            "allow_test_url": self.allow_test_url,
            "checks": [item.as_dict() for item in self.checks],
        }
        payload.update(self.hero)
        return payload


class _HtmlScan(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str]]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        mapped = {key.lower(): (value or "") for key, value in attrs}
        self.tags.append((tag.lower(), mapped))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


def _resolve_path(value: str | Path | None, default: Path) -> Path:
    raw = default if value is None else Path(value)
    if raw.is_absolute():
        return raw
    cwd_candidate = Path.cwd() / raw
    if cwd_candidate.exists():
        return cwd_candidate
    return ROOT / raw


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _is_blank_url(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def _payment_url_problem(url: str, *, allow_test_url: bool) -> str | None:
    stripped = url.strip()
    parsed = urlparse(stripped)
    if parsed.scheme != "https":
        return f"non-HTTPS Stripe URL {stripped!r}"
    if parsed.netloc != "buy.stripe.com":
        return f"Stripe URL host must be buy.stripe.com, got {stripped!r}"
    path = parsed.path.lstrip("/")
    if not path.startswith("test_"):
        return f"live Stripe URL is not allowed: {stripped!r}"
    if not allow_test_url:
        return (
            f"test-mode Stripe URL requires --allow-test-url: {stripped!r}"
        )
    return None


def _scan_html(text: str) -> _HtmlScan:
    parser = _HtmlScan()
    parser.feed(text)
    parser.close()
    return parser


def _attr_is_external(value: str) -> bool:
    return bool(EXTERNAL_URL_RE.match(value.strip()))


def _ignored_local_target(value: str) -> bool:
    stripped = value.strip()
    if not stripped:
        return True
    lowered = stripped.lower()
    return (
        stripped.startswith("#")
        or lowered.startswith("mailto:")
        or lowered.startswith("data:")
    )


def _local_target_path(value: str) -> str:
    stripped = value.strip()
    stripped = stripped.split("#", 1)[0]
    stripped = stripped.split("?", 1)[0]
    return stripped


def _check_launch_scope(catalog: dict[str, Any], result: KitCheckResult) -> None:
    items = catalog.get("items")
    if not isinstance(items, list) or not items:
        result.add("K-01 launch scope", False, "catalog items list is missing or empty")
        return

    scoped = [item for item in items if isinstance(item, dict) and item.get("launch_scope") is True]
    launched = [
        item
        for item in items
        if isinstance(item, dict) and item.get("launch_status") == "LAUNCH"
    ]
    scoped_skus = [str(item.get("sku")) for item in scoped]
    launched_skus = [str(item.get("sku")) for item in launched]

    if scoped_skus == [HERO_SKU] and launched_skus == [HERO_SKU]:
        hero = scoped[0]
        if hero.get("launch_status") == "LAUNCH" and hero.get("launch_scope") is True:
            result.add(
                "K-01 launch scope",
                True,
                f"{HERO_SKU} is the only launch_scope item and launch_status is LAUNCH",
            )
            return

    result.add(
        "K-01 launch scope",
        False,
        (
            f"{HERO_SKU} must be the only item with launch_scope true and "
            f"launch_status LAUNCH; launch_scope={scoped_skus or ['(none)']}, "
            f"LAUNCH={launched_skus or ['(none)']}"
        ),
    )


def _hero_item(catalog: dict[str, Any]) -> dict[str, Any] | None:
    items = catalog.get("items")
    if not isinstance(items, list):
        return None
    for item in items:
        if isinstance(item, dict) and item.get("sku") == HERO_SKU:
            return item
    return None


def _check_hero_math(catalog: dict[str, Any], result: KitCheckResult) -> None:
    hero = _hero_item(catalog)
    if hero is None:
        result.add("K-03/K-04 math", False, f"{HERO_SKU} is missing from catalog items")
        return

    landed = hero.get("landed_cost_cents")
    price = hero.get("list_price_cents")
    if isinstance(landed, bool) or not isinstance(landed, int) or landed < 0:
        result.add("K-03/K-04 math", False, f"{HERO_SKU} landed_cost_cents must be a non-negative int")
        return
    if isinstance(price, bool) or not isinstance(price, int) or price <= 0:
        result.add("K-03/K-04 math", False, f"{HERO_SKU} list_price_cents must be a positive int")
        return

    # Locked plain floor: ceil(landed / 0.70) == (landed*100 + 69) // 70.
    plain = plain_floor_cents(landed)
    inclusive = fee_inclusive_floor_cents(landed)
    fee = stripe_fee_cents(price)
    net = net_contribution_cents(price, landed)
    margin = net_margin_ratio(price, landed)
    clears_plain = price >= plain
    clears_inclusive = price >= inclusive and clears_min_margin(price, landed)
    passed = clears_plain and clears_inclusive

    result.hero = {
        "sku": HERO_SKU,
        "landed_cost_cents": landed,
        "landed": cents_to_dollars(landed),
        "list_price_cents": price,
        "list_price": cents_to_dollars(price),
        "plain_floor_cents": plain,
        "plain_floor": cents_to_dollars(plain),
        "fee_inclusive_floor_cents": inclusive,
        "fee_inclusive_floor": cents_to_dollars(inclusive),
        "stripe_fee_cents": fee,
        "stripe_fee": cents_to_dollars(fee),
        "net_profit_cents": net,
        "net_profit": cents_to_dollars(net),
        "net_margin": f"{margin:.4f}",
        "net_margin_pct": f"{margin:.2%}",
    }
    detail = (
        f"list_price_cents={price} plain_floor={plain} fee_inclusive_floor={inclusive} "
        f"stripe_fee=${cents_to_dollars(fee)} ({fee} cents) "
        f"net_margin={margin:.2%}"
    )
    if not passed:
        detail = (
            f"list_price_cents={price} does not clear plain floor {plain} and "
            f"fee-inclusive floor {inclusive}; stripe_fee=${cents_to_dollars(fee)} "
            f"({fee} cents) net_margin={margin:.2%}"
        )
    result.add("K-03/K-04 math", passed, detail)


def _catalog_payment_urls(catalog: dict[str, Any]) -> list[tuple[str, object]]:
    found: list[tuple[str, object]] = []
    meta = catalog.get("meta")
    if isinstance(meta, dict):
        found.append(("meta.stripe_payment_link_url", meta.get("stripe_payment_link_url")))
    items = catalog.get("items")
    if isinstance(items, list):
        for item in items:
            if not isinstance(item, dict):
                continue
            sku = item.get("sku", "?")
            found.append((f"{sku}.stripe_payment_link_url", item.get("stripe_payment_link_url")))
    return found


def _check_stripe_urls(
    catalog: dict[str, Any],
    files: dict[str, str],
    *,
    allow_test_url: bool,
    result: KitCheckResult,
) -> None:
    problems: list[str] = []
    for label, value in _catalog_payment_urls(catalog):
        if _is_blank_url(value):
            continue
        if not isinstance(value, str):
            problems.append(f"{label} must be null, empty, or a string URL")
            continue
        if not allow_test_url:
            problems.append(f"{label} must be null/empty unless --allow-test-url is set")
            continue
        problem = _payment_url_problem(value, allow_test_url=True)
        if problem:
            problems.append(f"{label}: {problem}")

    for filename, text in files.items():
        for match in STRIPE_URL_RE.finditer(text):
            url = match.group(0)
            problem = _payment_url_problem(url, allow_test_url=allow_test_url)
            if problem:
                problems.append(f"{filename}: {problem}")
            elif not allow_test_url:
                problems.append(
                    f"{filename}: Stripe Payment Link URL must stay empty unless --allow-test-url"
                )

    if problems:
        result.add("Stripe URL hygiene", False, "; ".join(problems))
        return
    if allow_test_url:
        detail = "Payment Link URLs are empty or https://buy.stripe.com/test_..."
    else:
        detail = "meta and item stripe_payment_link_url values are null/empty"
    result.add("Stripe URL hygiene", True, detail)


def _check_secrets(files: dict[str, str], result: KitCheckResult) -> None:
    hits: list[str] = []
    for filename, text in files.items():
        for prefix in SECRET_PREFIXES:
            if prefix in text:
                hits.append(f"{filename} contains {prefix}")
    if hits:
        result.add("secret hygiene", False, "; ".join(hits))
        return
    result.add(
        "secret hygiene",
        True,
        "no Stripe secret/key prefixes in catalog.json, kit.html, or index.html",
    )


def _check_disclaimer(files: dict[str, str], result: KitCheckResult) -> None:
    missing_html = [name for name, text in files.items() if DISCLAIMER not in text]
    if missing_html:
        result.add(
            "NOT MEDICAL ADVICE",
            False,
            "missing NOT MEDICAL ADVICE in " + ", ".join(missing_html),
        )
        return
    result.add("NOT MEDICAL ADVICE", True, "kit.html and index.html contain NOT MEDICAL ADVICE")


def _check_external_resources(
    html_files: dict[str, tuple[Path, str]],
    result: KitCheckResult,
) -> None:
    problems: list[str] = []
    for name, (_path, text) in html_files.items():
        parsed = _scan_html(text)
        for tag, attrs in parsed.tags:
            if tag not in EXTERNAL_RESOURCE_TAGS:
                continue
            for attr in LINK_ATTRS:
                value = attrs.get(attr, "")
                if value and _attr_is_external(value):
                    problems.append(f"{name}: <{tag} {attr}={value!r}> is external")
    if problems:
        result.add("external resources", False, "; ".join(problems))
        return
    result.add(
        "external resources",
        True,
        "no external script/link/img/iframe/video/audio/source tags",
    )


def _target_inside_root(html_path: Path, target: Path) -> bool:
    try:
        html_path.resolve().relative_to(ROOT.resolve())
    except ValueError:
        return True
    try:
        target.resolve().relative_to(ROOT.resolve())
    except ValueError:
        return False
    return True


def _check_local_links(
    html_files: dict[str, tuple[Path, str]],
    result: KitCheckResult,
) -> None:
    problems: list[str] = []
    for name, (path, text) in html_files.items():
        parsed = _scan_html(text)
        html_dir = path.resolve().parent
        for tag, attrs in parsed.tags:
            for attr in LINK_ATTRS:
                if attr not in attrs:
                    continue
                value = attrs[attr]
                if _ignored_local_target(value):
                    continue
                if tag == "a" and attr == "href" and value.strip().lower().startswith("https://"):
                    continue
                if _attr_is_external(value):
                    problems.append(f"{name}: {attr}={value!r} is not a local relative path")
                    continue
                rel = _local_target_path(value)
                if not rel:
                    continue
                target = (html_dir / rel).resolve()
                if not target.is_file():
                    problems.append(f"{name}: {attr}={value!r} does not resolve to a file")
                    continue
                if not _target_inside_root(path, target):
                    problems.append(f"{name}: {attr}={value!r} resolves outside the repository")
    if problems:
        result.add("local links", False, "; ".join(problems))
        return
    result.add("local links", True, "local relative href/src attributes resolve to files")


def evaluate_kit_check(
    *,
    catalog: str | Path | None = None,
    kit_html: str | Path | None = None,
    index_html: str | Path | None = None,
    allow_test_url: bool = False,
) -> KitCheckResult:
    result = KitCheckResult(allow_test_url=allow_test_url)
    catalog_path = _resolve_path(catalog, DEFAULT_CATALOG)
    kit_html_path = _resolve_path(kit_html, DEFAULT_KIT_HTML)
    index_html_path = _resolve_path(index_html, DEFAULT_INDEX_HTML)

    missing = [
        str(path)
        for path in (catalog_path, kit_html_path, index_html_path)
        if not path.is_file()
    ]
    if missing:
        result.add("input files", False, "missing file(s): " + ", ".join(missing))
        return result

    try:
        catalog_text = _read_text(catalog_path)
        kit_html_text = _read_text(kit_html_path)
        index_html_text = _read_text(index_html_path)
        catalog_data = json.loads(catalog_text)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        result.add("input files", False, f"could not read launch files: {exc}")
        return result

    if not isinstance(catalog_data, dict):
        result.add("input files", False, "catalog JSON must be an object")
        return result

    files = {
        catalog_path.name: catalog_text,
        kit_html_path.name: kit_html_text,
        index_html_path.name: index_html_text,
    }
    html_files = {
        kit_html_path.name: (kit_html_path, kit_html_text),
        index_html_path.name: (index_html_path, index_html_text),
    }

    _check_launch_scope(catalog_data, result)
    _check_hero_math(catalog_data, result)
    _check_stripe_urls(
        catalog_data,
        files,
        allow_test_url=allow_test_url,
        result=result,
    )
    _check_secrets(files, result)
    _check_disclaimer(
        {kit_html_path.name: kit_html_text, index_html_path.name: index_html_text},
        result,
    )
    _check_external_resources(html_files, result)
    _check_local_links(html_files, result)
    return result


def format_kit_check(result: KitCheckResult) -> str:
    lines = [
        f"{'PASS' if item.passed else 'FAIL'}  {item.name}: {item.detail}"
        for item in result.checks
    ]
    if result.hero:
        lines.append(
            "Hero margin: "
            f"list=${result.hero['list_price']} "
            f"plain_floor=${result.hero['plain_floor']} "
            f"fee_inclusive_floor=${result.hero['fee_inclusive_floor']} "
            f"stripe_fee=${result.hero['stripe_fee']} "
            f"net_margin={result.hero['net_margin_pct']}"
        )
    lines.append("PASS" if result.passed else "FAIL")
    return "\n".join(lines) + "\n"


def add_kit_check_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--catalog",
        default=str(DEFAULT_CATALOG),
        help="path to docs/kit/catalog.json",
    )
    parser.add_argument(
        "--kit-html",
        default=str(DEFAULT_KIT_HTML),
        help="path to docs/kit/kit.html",
    )
    parser.add_argument(
        "--index-html",
        default=str(DEFAULT_INDEX_HTML),
        help="path to docs/index.html",
    )
    parser.add_argument(
        "--allow-test-url",
        action="store_true",
        help="allow https://buy.stripe.com/test_... Payment Link URLs",
    )
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")


def run_kit_check(args: argparse.Namespace) -> int:
    result = evaluate_kit_check(
        catalog=args.catalog,
        kit_html=args.kit_html,
        index_html=args.index_html,
        allow_test_url=args.allow_test_url,
    )
    if args.json:
        json.dump(result.as_dict(), sys.stdout, indent=2)
        print()
    else:
        sys.stdout.write(format_kit_check(result))
    return 0 if result.passed else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m isurvive kit-check",
        description=(
            "Launch-readiness preflight for the Hero kit storefront: "
            "K-01 scope, K-03/K-04 floors, Stripe URL/secret hygiene, "
            "and static-site safety."
        ),
    )
    add_kit_check_arguments(parser)
    args = parser.parse_args(argv)
    return run_kit_check(args)


if __name__ == "__main__":
    raise SystemExit(main())
