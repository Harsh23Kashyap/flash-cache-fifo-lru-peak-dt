# Third-party notices

## Design guidance

- Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), licensed CC BY 4.0, read at commit 620163e (skills/unslop/SKILL.md and skills/unslop/references/signs.md). The site's design pass and website/UNSLOP_REVIEW.md follow its signs list and checklist. No code, text or image from it is copied into the site.

## Site build tools

These run at build time only; they are dev dependencies in website/package.json and are not copied into website/dist except for the small module loader Vite adds to the bundle.

- Vite 7.3.8, MIT License.
- TypeScript 5.9.3, Apache License 2.0.

## Simulator and data

- BCacheSim (https://github.com/wonglkd/BCacheSim; its README names Daniel Lin-Kit Wong as the contact), Apache License 2.0, commit ddeb2d8035483b5943fa57df1932ffc7d1134b6d. Run from a separate clone; no file from it is copied into this package.
- Meta Tectonic bulk storage traces and the released Baleen results (https://ftp.pdl.cmu.edu/pub/datasets/Baleen24/), Apache License 2.0 as stated on the dataset page. Not redistributed; codex-tasks.json downloads them and checks their sha256.

## Python packages

Installed from environment/uv.lock and not copied into this package. Licenses from their installed metadata: numpy and pandas BSD-3-Clause, scikit-learn new BSD, pytest, spookyhash and redis MIT. The other locked packages keep their own licenses.

## Research sources

The paper, simulator and trace licenses are listed in SOURCES.md. Nothing from the Baleen-FAST24 artifact repository, which has no license file, is copied into public files.
