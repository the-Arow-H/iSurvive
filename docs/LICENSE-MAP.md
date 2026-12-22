# Upstream license map

Authoritative record of licenses for projects iSurvive may reference, package beside, or refuse to vendor.

**iSurvive repository license (current `main`):** Apache-2.0 (`LICENSE`).  
**Verification date:** 2026-12-21. Each row was checked by reading the upstream LICENSE file at the URL below.  
**This document does not change the repository license.** Sir locks iSurvive's own license in [`LICENSING-DECISION.md`](./LICENSING-DECISION.md).

Open PR #3 (`cursor/na-field-guide-v01-ad55`) adds MIT app code and CC BY-SA 4.0 content. That PR is unmerged. This map records upstream facts so contributors can decide without duplicating or conflicting with PR #3.

## How to read the table

| Column | Meaning |
| --- | --- |
| Project | Upstream project iSurvive may mention or interoperate with |
| Upstream License | License identified from the upstream LICENSE file on 2026-12-21 |
| Upstream LICENSE URL | Direct URL to the license text that was read |
| Date Verified | Calendar date the URL and license text were checked |
| Apache-2.0 Compatibility | Whether that upstream license can be combined into this Apache-2.0 tree |
| Allowed iSurvive Use | What iSurvive may do until Sir locks a different policy |

## Verified upstream licenses

| Project | Upstream License | Upstream LICENSE URL | Date Verified | Apache-2.0 Compatibility | Allowed iSurvive Use |
| --- | --- | --- | --- | --- | --- |
| N.O.M.A.D. | Apache-2.0 | https://github.com/Crosstalk-Solutions/project-nomad/blob/main/LICENSE | 2026-12-21 | Compatible | Compatible dependency; package by reference as a content-pack target |
| Cashu | MIT | https://github.com/cashubtc/nutshell/blob/main/LICENSE.md | 2026-12-21 | Compatible with MIT notice retained | Compatible dependency; link-out |
| Bitchat | Unlicense | https://github.com/permissionlesstech/bitchat/blob/main/LICENSE | 2026-12-21 | Compatible (public-domain dedication) | Compatible dependency; link-out |
| Trail Sense | MIT | https://github.com/kylecorry31/Trail-Sense/blob/main/LICENSE | 2026-12-21 | Compatible with MIT notice retained | Link-out; compatible dependency if later vendored with notice |
| Organic Maps (code) | Apache-2.0 | https://github.com/organicmaps/organicmaps/blob/master/LICENSE | 2026-12-21 | Compatible for application code | Link-out (`geo:` URIs). Map data is a separate license and must be verified before bundling |
| Meshtastic | GPL-3.0 | https://github.com/meshtastic/firmware/blob/develop/LICENSE | 2026-12-21 | Incompatible to vendor into this Apache-2.0 tree | Never vendor. Link-out and docs only. Apache-2.0 code may sit beside Meshtastic as a separate program |
| Kiwix | GPL-3.0 | https://github.com/kiwix/kiwix-android/blob/main/COPYING | 2026-12-21 | Incompatible to vendor into this Apache-2.0 tree | Never vendor. Package iSurvive content as ZIM by reference |
| Briar | GPL-3.0+ | https://github.com/briar/briar/blob/master/LICENSE.txt | 2026-12-21 | Incompatible to vendor into this Apache-2.0 tree | Never vendor. Documentation reference only |
| Reticulum | Custom Reticulum License (MIT-style plus harm and AI-training restrictions) | https://github.com/markqvist/Reticulum/blob/master/LICENSE | 2026-12-21 | Not OSI; additional restrictions conflict with Apache-2.0 reuse | Do not integrate by default, pending Sir policy lock |

## Policy notes

### One-way GPL rule

Apache-2.0 code may be included in a GPL-3.0 work. GPL-3.0 code may not be copied into this Apache-2.0 repository. Meshtastic, Kiwix, and Briar stay outside the tree: link out, document, or package iSurvive's own content for those apps to open.

### N.O.M.A.D.

Read `LICENSE` at Crosstalk-Solutions/project-nomad on 2026-12-21. The file is Apache License 2.0, copyright 2024-2026 Crosstalk Solutions LLC. GitHub SPDX is Apache-2.0. iSurvive may target N.O.M.A.D. as a content-pack host and keep N.O.M.A.D. code out of this tree unless a later change vendors it with Apache notices.

### Cashu

The table row uses Nutshell (`cashubtc/nutshell` `LICENSE.md`), which is the MIT License, copyright 2022 calle. The same MIT text was also read on 2026-12-21 for:

- Nuts: https://github.com/cashubtc/nuts/blob/main/LICENSE
- cashu.me: https://github.com/cashubtc/cashu.me/blob/main/LICENSE.md

If Cashu code is later copied into this repo, keep the MIT copyright and permission notice.

### Bitchat

Read `LICENSE` at permissionlesstech/bitchat on 2026-12-21. The file is the Unlicense (public-domain dedication). GitHub SPDX is Unlicense.

### Trail Sense

Read `LICENSE` at kylecorry31/Trail-Sense on 2026-12-21. The file is the MIT License, copyright 2020 Kyle Corry. Default iSurvive use is deep-link / link-out.

### Organic Maps

Read `LICENSE` at organicmaps/organicmaps on 2026-12-21. The application code license is Apache License 2.0. The project README states that binary data files, including `.mwm` map files, are under a **separate** license (`DATA_LICENSE.txt`). GitHub SPDX for the repository is `NOASSERTION` because code and data licenses differ.

**Map data license is separate and must be verified before bundling.** Until that verification is recorded here, iSurvive links out to Organic Maps and does not redistribute Organic Maps map data.

### Meshtastic

Read `LICENSE` at meshtastic/firmware on 2026-12-21 (default branch `develop`). The file is GNU GPL version 3. GitHub SPDX is GPL-3.0. **Never vendor** Meshtastic firmware or other GPL Meshtastic code into this repository.

### Kiwix

The table row uses kiwix-android `COPYING`, which is GNU GPL version 3. libkiwix `COPYING` was also read on 2026-12-21 and is GNU GPL version 3: https://github.com/kiwix/libkiwix/blob/main/COPYING

**Never vendor** Kiwix reader or library code. iSurvive may prepare its own content for Kiwix to open (ZIM by reference) without copying GPL sources into this tree.

### Briar

Read `LICENSE.txt` at the GitHub mirror `briar/briar` on 2026-12-21. The header states GPL version 3 **or any later version**. GitHub SPDX is `NOASSERTION` because the file starts with a project copyright header before the GPL text. Canonical development is at https://code.briarproject.org/briar/briar. **Never vendor** Briar code.

### Reticulum

Read `LICENSE` at markqvist/Reticulum on 2026-12-21. The file is titled "Reticulum License", copyright 2016-2026 Mark Qvist. It is MIT-style and adds:

- a ban on use in systems whose functions include purposefully harming human beings
- a ban on use, directly or indirectly, in creating an artificial intelligence, machine learning, or language-model training dataset

GitHub SPDX is `NOASSERTION`. The license is not an OSI-approved open-source license. **Do not integrate by default**, pending Sir policy lock.

## What this map does not do

- It does not relicense iSurvive. `main` remains Apache-2.0 until Sir locks an option in `LICENSING-DECISION.md`.
- It does not merge, rewrite, or replace PR #3.
- It does not authorize copying GPL, custom-restricted, or unverified map-data files into this tree.
- Re-verify a row when an upstream LICENSE URL or license text changes, and update **Date Verified**.
