# Licensing decision (Sir lock required)

This document lays out three concrete license options for iSurvive. **It does not pick an option.** Sir locks the choice.

Current facts on 2026-12-21:

- `main` is Apache-2.0 (`LICENSE`, GitHub SPDX Apache-2.0). House lock recorded 2026-09-05: Apache-2.0.
- Open PR #3 (`Add offline North America field guide v0.1`) adds MIT app code (`app/LICENSE`) and CC BY-SA 4.0 survival-guide content (`LICENSE-CONTENT`) inside this Apache-2.0 repository. PR #3 is unmerged.
- Upstream projects iSurvive may reference are recorded in [`LICENSE-MAP.md`](./LICENSE-MAP.md). GPL-3.0 projects (Meshtastic, Kiwix, Briar) stay unvendored under every option below. Reticulum stays "do not integrate by default" until Sir locks otherwise.

Until Sir writes a lock, contributors treat `main` as Apache-2.0 and treat PR #3's MIT / CC BY-SA split as proposed, not adopted.

## Option 1 — Apache-2.0 everywhere (code + docs/content)

All iSurvive code, documentation, and survival-guide content ship under Apache-2.0, matching the current `LICENSE` file.

**What changes if locked:** PR #3 would need its MIT app license and CC BY-SA content license rewritten to Apache-2.0 before or as part of merge. New docs and content land as Apache-2.0.

**Kit bundles:** A sold kit may include Apache-2.0 docs and guide files if the Apache notice and `LICENSE` travel with the copy. Recipients may reuse that material under Apache-2.0, including in closed derivative products, subject to Apache attribution and notice rules.

**Contributors:** One inbound license for code and content. Patent grant follows Apache-2.0.

## Option 2 — Apache-2.0 code + CC BY-SA 4.0 survival guide content

Application and library **code** stays Apache-2.0. Survival-guide **content** (Markdown pages, derived field notes, printed guide excerpts) ships under CC BY-SA 4.0.

**What changes if locked:** The repository needs a clear split: Apache-2.0 for code, CC BY-SA 4.0 for content, with both license texts present. PR #3 already uses CC BY-SA 4.0 for content; its MIT app license would still need to become Apache-2.0.

**Attribution and share-alike (hardware kit bundles and derivative guides):**

- **Attribution:** Anyone who copies or redistributes the guide content, including a printed booklet or offline files packed with a hardware kit, must keep the CC BY-SA credit, license notice, and a link to the license.
- **Share-alike:** A derivative guide (translated, shortened, biome-adapted, or remixed) must itself be offered under CC BY-SA 4.0 (or a compatible later BY-SA version). Downstream authors cannot relicense those derivative guides as Apache-2.0 or as closed text.
- **Hardware kit bundles:** The physical kit hardware is not automatically CC-licensed. Guide files, printed cards, and QR-linked copies that ship **with** the kit are CC BY-SA 4.0 content. The kit listing, packing slip, and any bundled media need the attribution and share-alike notice for that content.
- **Code vs content boundary:** App source, scripts, and schemas stay Apache-2.0. Guide prose, plant cards, and similar authored survival pages are the CC BY-SA 4.0 work. Mixing a CC BY-SA paragraph into Apache-2.0 source comments, or relicensing guide pages as Apache-2.0, would break the split.

**Contributors:** Content authors accept share-alike. Code authors stay on Apache-2.0. Review must keep the two trees labeled.

## Option 3 — PR #3 as built (MIT app code + CC BY-SA 4.0 content inside Apache-2.0 repo)

Keep the repository root Apache-2.0 as on `main`, and adopt PR #3 as implemented: guide **app code** under MIT (`app/LICENSE`) and guide **content** under CC BY-SA 4.0 (`LICENSE-CONTENT`).

**What changes if locked:** PR #3's license split becomes the project rule. `main` would then contain Apache-2.0 (kit hub, operator, Python package), MIT (guide app), and CC BY-SA 4.0 (guide content).

**Kit bundles:** Same CC BY-SA attribution and share-alike duties as Option 2 for guide content. Guide app binaries or source copies would also carry the MIT notice. Kit firmware/docs that remain Apache-2.0 keep Apache notices.

**Contributors:** Three licenses in one repository. MIT does not include Apache-2.0's patent grant. The 2026-09-05 house lock said Apache-2.0 and "do not switch to MIT"; locking Option 3 would replace that lock.

## Comparison

| Option | Pros | Cons | Kit-resale impact | Contributor friction |
| --- | --- | --- | --- | --- |
| 1. Apache-2.0 everywhere | One license; matches current `main` and the 2026-09-05 house lock; Apache patent grant covers code and docs; simplest notices | Survival-guide derivatives may be closed or relicensed; weaker share-alike protection for authored guide pages | Kit may ship Apache-2.0 docs/guide copies with Apache notice; buyers may reuse under Apache-2.0 | Lowest: one inbound license for code and content |
| 2. Apache-2.0 code + CC BY-SA 4.0 content | Code stays on the house Apache-2.0 lock; guide derivatives stay share-alike; content reuse requires attribution | Two licenses to explain; kit packs and printed guides must carry CC BY-SA notices; derivative guides cannot be relicensed Apache-2.0 | Hardware sale stays a hardware sale; bundled guide copies must keep attribution and share-alike; derivative printed guides stay CC BY-SA 4.0 | Medium: code vs content split must stay labeled |
| 3. PR #3 as built (MIT app + CC BY-SA content in Apache-2.0 repo) | Matches the unmerged PR #3 tree as written; content share-alike already drafted there | Three licenses; MIT app code conflicts with the Apache-2.0 house lock; MIT lacks Apache's patent grant | Kit notices must cover Apache-2.0, MIT, and CC BY-SA 4.0; bundled guides still carry share-alike | Highest: contributors must know which path is Apache-2.0, MIT, or CC BY-SA |

## Rules that apply under every option

- Do not copy Meshtastic, Kiwix, or Briar GPL code into this repository.
- Do not bundle Organic Maps map data until the separate map-data license is verified and recorded in `LICENSE-MAP.md`.
- Do not integrate Reticulum by default while its custom AI-training restriction is unlocked.
- Do not treat this draft as a license change. Sir locks one option in writing.

## Sir lock

Sir records the chosen option here (leave blank until locked):

- Chosen option: ________
- Date: ________
- Notes: ________
