# Empire batch 650d — manual resolver A (rows 1–450)

Generated: `2026-12-10T15:39:15+00:00`  
Input: `brain/data/empire_user_list_650d.txt` (650 rows), `brain/data/empire_batch_650d_candidates_report.txt`, `brain/data/empire_batch_650d_aliases.json` (`unresolved` block).  
Output: `brain/data/empire_batch_650d_manual_a.json` (this report's data) + this file.

## Scope

All **114** rows of the 404 list with `num <= 450` were worked. The task brief guessed "~57 rows"; the actual count in the candidates report is **114** (the report holds 200 rows total: 114 with `num<=450`, 86 with `num>=451` — the latter are resolver B's scope). Every one of the 114 is accounted for below; none is silently dropped.

## Method (strict, API-verified)

1. `GET /repos/<listed slug>` for all 114 listed slugs — **all 114 return 404** (no silent renames left; GitHub would have redirected a rename).
2. For every 404, the owner's repo list was pulled (`/orgs/<owner>/repos` then `/users/<owner>/repos`, up to 500 repos) and compared against the listed repo name (normalised: lower-case, separators stripped, substring both ways).
3. `GET /search/repositories?q=<name>+in:name` for the well-known projects whose listed owner was wrong (typo / old handle / different org).
4. Every candidate that looked like the same project was opened and checked for: exact/same name, description matching the named project, README evidence (owner moves), or an in-tree content probe (`/repos/<slug>/contents/<path>`) proving the named docs/samples/scripts/mods actually live in the parent repo.
5. Every accepted slug was re-read with `GET /repos/<slug>` and its `full_name` asserted — license (spdx), `size_kb`, `archived`, `default_branch`, stars are recorded from that response. Monorepo packages were additionally proven with a `contents` probe.
6. Not accepted: bare name matches under unrelated owners, forks/successors of deleted projects, and non-GitHub forges (those go to `no_github` with the official home).

## Counts

| bucket | rows |
|---|---|
| rows covered (num ≤ 450) | 114 |
| **aliases** (verified upstream repo) | **41** |
| **no-github** (project is not on GitHub) | **14** |
| **unresolved** (cannot verify) | **59** |
| — of which `high` confidence | 21 |
| — of which `medium` confidence | 20 |

Alias mechanisms: `monorepo` 4, `org-listing` 7, `rename` 5, `search` 8, `subpath-parent` 17.

## Accepted aliases

| num | listed as | → verified slug | how | conf | license | stars | size_kb | branch | archived |
|---|---|---|---|---|---|---|---|---|---|
| 69 | `vmware-tanzu/vscode-spring-boot-dashboard` | `microsoft/vscode-spring-boot-dashboard` | rename | high | NOASSERTION | 74 | 9810 | main | False |
| 79 | `devcontainers/feat` | `devcontainers/features` | org-listing | medium | MIT | 1562 | 6944 | main | False |
| 92 | `streetsidesoftware/code-spell-checker` | `streetsidesoftware/vscode-spell-checker` | rename | medium | NOASSERTION | 1693 | 77394 | main | False |
| 159 | `fluttercommunity/url_launcher` | `flutter/packages` | monorepo | high | BSD-3-Clause | 5354 | 230339 | main | False |
| 160 | `fluttercommunity/image_picker` | `flutter/packages` | monorepo | high | BSD-3-Clause | 5354 | 230339 | main | False |
| 162 | `ravenzip/awesome_notifications` | `rafaelsetragni/awesome_notifications` | search | high | Apache-2.0 | 826 | 224337 | master | False |
| 174 | `simc/drift` | `simolus3/drift` | search | high | MIT | 3307 | 37183 | develop | False |
| 176 | `IO-Init/HiveCE` | `IO-Design-Team/hive_ce` | search | high | NOASSERTION | 362 | 31028 | main | False |
| 184 | `fluttercommunity/in_app_purchase` | `flutter/packages` | monorepo | high | BSD-3-Clause | 5354 | 230339 | main | False |
| 193 | `fluttercommunity/local_auth` | `flutter/packages` | monorepo | high | BSD-3-Clause | 5354 | 230339 | main | False |
| 196 | `techouse/envied` | `petercinibulk/envied` | search | high | MIT | 233 | 379 | main | False |
| 281 | `Ardour/ardour-lua-scripts` | `Ardour/ardour` | subpath-parent | medium | NOASSERTION | 5508 | 308754 | master | False |
| 286 | `DISTRHO/Cardinal-Plugins` | `DISTRHO/Cardinal` | subpath-parent | medium | GPL-3.0 | 3302 | 13523 | main | False |
| 289 | `mtytel/helm-presets` | `mtytel/helm_patches` | org-listing | medium | None | 18 | 514 | master | True |
| 291 | `sonic-pi-net/sonic-pi-samples` | `sonic-pi-net/sonic-pi` | subpath-parent | medium | NOASSERTION | 12321 | 476333 | dev | False |
| 298 | `cinder/Cinder-Samples` | `cinder/Cinder` | subpath-parent | medium | NOASSERTION | 5550 | 436314 | master | False |
| 303 | `Unity-Technologies/perception` | `Unity-Technologies/com.unity.perception` | rename | high | NOASSERTION | 998 | 335220 | main | False |
| 306 | `Unity-Technologies/XRI-Examples` | `Unity-Technologies/XR-Interaction-Toolkit-Examples` | org-listing | medium | NOASSERTION | 1320 | 312102 | main | False |
| 308 | `Unity-Technologies/OpenXR-Unity-MixedReality-Samples` | `microsoft/OpenXR-Unity-MixedReality-Samples` | search | high | MIT | 264 | 79710 | main | False |
| 310 | `Unity-Technologies/com.unity.cinemachine-examples` | `Unity-Technologies/com.unity.cinemachine` | subpath-parent | medium | None | 724 | 124618 | main | False |
| 313 | `nathanhoel/godot_dialogue_manager` | `nathanhoad/godot_dialogue_manager` | search | high | MIT | 4034 | 10155 | main | False |
| 332 | `CleverRaven/Cataclysm-DDA-Mods` | `CleverRaven/Cataclysm-DDA` | subpath-parent | medium | NOASSERTION | 13643 | 12550559 | master | False |
| 333 | `crawl/crawl-tiles` | `crawl/tiles` | org-listing | medium | NOASSERTION | 147 | 7188 | master | False |
| 335 | `paxed/junethack` | `junethack/Junethack` | search | high | NOASSERTION | 22 | 51529 | master | False |
| 337 | `00-Evan/shattered-pixel-dungeon-wiki` | `00-Evan/shattered-pixel-dungeon` | subpath-parent | medium | GPL-3.0 | 6942 | 198380 | master | False |
| 338 | `watabou/pixel-dungeon-wiki` | `watabou/pixel-dungeon` | subpath-parent | medium | GPL-3.0 | 4008 | 8161 | master | False |
| 341 | `CorsixTH/CorsixTH-Lua` | `CorsixTH/CorsixTH` | subpath-parent | medium | NOASSERTION | 4775 | 49546 | master | False |
| 346 | `hedgewars/maps` | `hedgewars/hw` | subpath-parent | medium | GPL-2.0 | 579 | 699393 | master | False |
| 347 | `teeworlds/maps` | `teeworlds/teeworlds-maps` | org-listing | high | NOASSERTION | 31 | 464 | master | False |
| 348 | `ddnet/maps` | `ddnet/ddnet-maps` | org-listing | high | None | 68 | 1317752 | master | False |
| 354 | `yenchenlin/BlenderNeRF` | `maximeraafat/BlenderNeRF` | search | high | MIT | 1018 | 2009 | main | False |
| 357 | `JacquesLucke/animation_nodes-docs` | `JacquesLucke/animation_nodes_manual` | org-listing | high | None | 56 | 196999 | master | False |
| 362 | `diffeomorphic/daz_importer` | `Diffeomorphic/import_daz` | rename | high | NOASSERTION | 205 | 8731 | master | False |
| 370 | `KIT-OPS/kitops` | `kitops-ml/kitops` | rename | high | Apache-2.0 | 1462 | 52311 | main | False |
| 399 | `alvr-org/docs` | `alvr-org/ALVR` | subpath-parent | high | MIT | 8174 | 44990 | main | False |
| 404 | `esphome/esphome-dev` | `esphome/esphome` | subpath-parent | high | NOASSERTION | 12263 | 143735 | dev | False |
| 408 | `tasmota/rules` | `tasmota/docs` | subpath-parent | medium | None | 189 | 138350 | master | False |
| 424 | `Aircoookie/WLED-effects` | `wled/WLED` | subpath-parent | medium | EUPL-1.2 | 19206 | 72053 | main | False |
| 435 | `pi-hole/unbound` | `pi-hole/docs` | subpath-parent | medium | CC-BY-SA-4.0 | 296 | 12285 | master | False |
| 444 | `coollabsio/services` | `coollabsio/coolify` | subpath-parent | medium | Apache-2.0 | 68135 | 130869 | main | False |
| 450 | `gethomepage/widgets` | `gethomepage/homepage` | subpath-parent | medium | GPL-3.0 | 34026 | 58418 | dev | False |

### Why each was accepted

- **69** `vmware-tanzu/vscode-spring-boot-dashboard` → `microsoft/vscode-spring-boot-dashboard` (rename/high): Spring Boot Dashboard extension moved from vmware-tanzu to microsoft; repo README still links the vmware.vscode-boot-dev-pack marketplace bundle.
- **79** `devcontainers/feat` → `devcontainers/features` (org-listing/medium): No devcontainers/feat; the org's only matching repo is devcontainers/features (Dev Container Features), listed name is truncated.
- **92** `streetsidesoftware/code-spell-checker` → `streetsidesoftware/vscode-spell-checker` (rename/medium): Repo behind the 'Code Spell Checker' VS Code extension ('a simple source code spell checker for code'); org has no repo literally named code-spell-checker (cspell is the engine).
- **159** `fluttercommunity/url_launcher` → `flutter/packages` (monorepo/high): url_launcher lives in flutter/packages/packages/url_launcher (+ 7 platform packages) - verified via contents API.
- **160** `fluttercommunity/image_picker` → `flutter/packages` (monorepo/high): image_picker lives in flutter/packages/packages/image_picker (+ platform packages) - verified via contents API.
- **162** `ravenzip/awesome_notifications` → `rafaelsetragni/awesome_notifications` (search/high): Exact repo name and description ('complete solution to create Local & Push Notifications'); listed owner ravenzip is an unrelated user, real author is rafaelsetragni.
- **174** `simc/drift` → `simolus3/drift` (search/high): drift (Dart/Flutter persistence lib) by Simon Binder; listed owner 'simc' has no such repo.
- **176** `IO-Init/HiveCE` → `IO-Design-Team/hive_ce` (search/high): HiveCE = Hive Community Edition ('a spiritual continuation of Hive v2'); owner is IO-Design-Team, listed IO-Init does not exist.
- **184** `fluttercommunity/in_app_purchase` → `flutter/packages` (monorepo/high): in_app_purchase lives in flutter/packages/packages/in_app_purchase (verified via contents API).
- **193** `fluttercommunity/local_auth` → `flutter/packages` (monorepo/high): local_auth lives in flutter/packages/packages/local_auth (verified via contents API).
- **196** `techouse/envied` → `petercinibulk/envied` (search/high): README is the ENVied package with pub.dev/packages/envied badge; listed owner techouse has no envied repo (only the unrelated 'envify').
- **281** `Ardour/ardour-lua-scripts` → `Ardour/ardour` (subpath-parent/medium): Ardour's Lua scripts ship in the main repo at share/scripts (verified via contents API); org has no separate ardour-lua-scripts repo.
- **286** `DISTRHO/Cardinal-Plugins` → `DISTRHO/Cardinal` (subpath-parent/medium): Cardinal's plugin collection is in-tree (DISTRHO/Cardinal/plugins, verified); no separate Cardinal-Plugins repo.
- **289** `mtytel/helm-presets` → `mtytel/helm_patches` (org-listing/medium): Author's own 'Synth patches for Helm' repo (archived); org has no helm-presets repo - patches are the Helm preset collection.
- **291** `sonic-pi-net/sonic-pi-samples` → `sonic-pi-net/sonic-pi` (subpath-parent/medium): Sonic Pi's samples ship in-tree at etc/samples (verified via contents API); no separate sonic-pi-samples repo.
- **298** `cinder/Cinder-Samples` → `cinder/Cinder` (subpath-parent/medium): Cinder's sample projects ship in-tree at samples/ (verified via contents API); org has no Cinder-Samples repo.
- **303** `Unity-Technologies/perception` → `Unity-Technologies/com.unity.perception` (rename/high): Same Unity org, repo renamed to the package name com.unity.perception ('Perception toolkit for sim2real training').
- **306** `Unity-Technologies/XRI-Examples` → `Unity-Technologies/XR-Interaction-Toolkit-Examples` (org-listing/medium): XRI = XR Interaction Toolkit; this is Unity's official examples repo for the XR Interaction Toolkit.
- **308** `Unity-Technologies/OpenXR-Unity-MixedReality-Samples` → `microsoft/OpenXR-Unity-MixedReality-Samples` (search/high): Exact repo name under microsoft (the OpenXR Unity Mixed Reality samples owner); listed Unity-Technologies owner never had it.
- **310** `Unity-Technologies/com.unity.cinemachine-examples` → `Unity-Technologies/com.unity.cinemachine` (subpath-parent/medium): Cinemachine samples ship in-tree (com.unity.cinemachine/Samples~, verified); no separate com.unity.cinemachine-examples repo.
- **313** `nathanhoel/godot_dialogue_manager` → `nathanhoad/godot_dialogue_manager` (search/high): Exact repo name + 'A powerful nonlinear dialogue system for Godot'; listed owner 'nathanhoel' is a typo of nathanhoad.
- **332** `CleverRaven/Cataclysm-DDA-Mods` → `CleverRaven/Cataclysm-DDA` (subpath-parent/medium): DDA mods ship in-tree at data/mods (verified via contents API); no separate Cataclysm-DDA-Mods repo.
- **333** `crawl/crawl-tiles` → `crawl/tiles` (org-listing/medium): DCSS artwork repo is crawl/tiles ('Artwork ... from Dungeon Crawl Stone Soup'); no crawl/crawl-tiles repo.
- **335** `paxed/junethack` → `junethack/Junethack` (search/high): Junethack tournament lives in the junethack org (capitalisation differs); listed paxed is only a player/dev.
- **337** `00-Evan/shattered-pixel-dungeon-wiki` → `00-Evan/shattered-pixel-dungeon` (subpath-parent/medium): SPD's wiki is the GitHub wiki of 00-Evan/shattered-pixel-dungeon (has_wiki=true); no separate -wiki repo.
- **338** `watabou/pixel-dungeon-wiki` → `watabou/pixel-dungeon` (subpath-parent/medium): Pixel Dungeon's wiki is the GitHub wiki of watabou/pixel-dungeon (has_wiki=true); no separate -wiki repo.
- **341** `CorsixTH/CorsixTH-Lua` → `CorsixTH/CorsixTH` (subpath-parent/medium): CorsixTH's Lua game code is in-tree (CorsixTH/Lua, verified); no separate CorsixTH-Lua repo.
- **346** `hedgewars/maps` → `hedgewars/hw` (subpath-parent/medium): Hedgewars maps ship in-tree (share/hedgewars/Data/Maps, verified); the hedgewars org only has hw.
- **347** `teeworlds/maps` → `teeworlds/teeworlds-maps` (org-listing/high): Official maps repo is teeworlds/teeworlds-maps ('Official teeworlds maps'); no teeworlds/maps.
- **348** `ddnet/maps` → `ddnet/ddnet-maps` (org-listing/high): Official maps repo is ddnet/ddnet-maps ('All released maps on DDraceNetwork'); no ddnet/maps.
- **354** `yenchenlin/BlenderNeRF` → `maximeraafat/BlenderNeRF` (search/high): Exact repo name; BlenderNeRF's author is maximeraafat, listed yenchenlin is the NeRF-pytorch author (wrong owner).
- **357** `JacquesLucke/animation_nodes-docs` → `JacquesLucke/animation_nodes_manual` (org-listing/high): Same owner, description 'Official documentation repository for the Animation Nodes Project'; repo renamed docs->manual.
- **362** `diffeomorphic/daz_importer` → `Diffeomorphic/import_daz` (rename/high): DAZ Importer was renamed to import_daz in the same owner account (other repos reference 'DAZ Importer').
- **370** `KIT-OPS/kitops` → `kitops-ml/kitops` (rename/high): KitOps moved from the KIT-OPS org to kitops-ml; exact repo name, CNCF ML packaging tool.
- **399** `alvr-org/docs` → `alvr-org/ALVR` (subpath-parent/high): ALVR documentation lives in the alvr-org/ALVR project (docs/wiki); the org has no separate docs repo.
- **404** `esphome/esphome-dev` → `esphome/esphome` (subpath-parent/high): The dev/docs site repo is superseded by esphome/esphome, which owns the docs and dev workflow.
- **408** `tasmota/rules` → `tasmota/docs` (subpath-parent/medium): Tasmota Rules are documented in tasmota/docs (docs/Rules.md verified); no tasmota/rules repo.
- **424** `Aircoookie/WLED-effects` → `wled/WLED` (subpath-parent/medium): WLED effects are implemented in-tree (wled00/FX*.cpp verified); no Aircoookie/WLED-effects repo.
- **435** `pi-hole/unbound` → `pi-hole/docs` (subpath-parent/medium): The Pi-hole unbound guide is docs/guides/dns/unbound.md in pi-hole/docs (verified); no pi-hole/unbound repo.
- **444** `coollabsio/services` → `coollabsio/coolify` (subpath-parent/medium): Coolify's one-click services live in coollabsio/coolify/templates (service-templates.json verified); no separate services repo.
- **450** `gethomepage/widgets` → `gethomepage/homepage` (subpath-parent/medium): Homepage widgets are in-tree at src/widgets (verified); gethomepage org has only homepage.

## Interesting mappings

- **Monorepo ownership (4 rows)** — `fluttercommunity/url_launcher|image_picker|in_app_purchase|local_auth` are all `flutter/packages` (BSD-3-Clause). Proven with `contents`: `packages/url_launcher` (8 packages), `packages/image_picker`, `packages/in_app_purchase`, `packages/local_auth` all exist, so these are the official homes, not forks.
- **Owner typos / old handles (7 rows)** — `simc/drift` → `simolus3/drift`; `nathanhoel/godot_dialogue_manager` → `nathanhoad/godot_dialogue_manager`; `ravenzip/awesome_notifications` → `rafaelsetragni/awesome_notifications`; `yenchenlin/BlenderNeRF` → `maximeraafat/BlenderNeRF` (yenchenlin is the NeRF-PyTorch author, unrelated); `techouse/envied` → `petercinibulk/envied` (README carries the `pub.dev/packages/envied` badge — `techouse` only has the unrelated `envify`); `paxed/junethack` → `junethack/Junethack`; `IO-Init/HiveCE` → `IO-Design-Team/hive_ce` ("Hive Community Edition" — `IO-Init` does not exist, `IO-Design-Team/hive_ce` has 362★).
- **True org moves/renames (5 rows)** — `vmware-tanzu/vscode-spring-boot-dashboard` → `microsoft/...` (its README still links the `vmware.vscode-boot-dev-pack` bundle); `KIT-OPS/kitops` → `kitops-ml/kitops`; `diffeomorphic/daz_importer` → `Diffeomorphic/import_daz` (same account, other repos still say "DAZ Importer"); `Unity-Technologies/perception` → `com.unity.perception` (Unity package-name rename); `JacquesLucke/animation_nodes-docs` → `animation_nodes_manual` ("Official documentation repository for the Animation Nodes Project").
- **In-tree "satellite" repos (subpath-parent, 17 rows)** — each proven with a `contents` probe rather than guessed: ALVR docs → `alvr-org/ALVR`; esphome-dev → `esphome/esphome`; Ardour Lua scripts → `Ardour/ardour/share/scripts`; Cardinal plugins → `DISTRHO/Cardinal/plugins`; Sonic Pi samples → `etc/samples`; Cinder samples → `samples/`; Cinemachine examples → `com.unity.cinemachine/Samples~`; Cataclysm mods → `data/mods`; CorsixTH Lua → `CorsixTH/Lua`; Hedgewars maps → `hedgewars/hw/share/hedgewars/Data/Maps`; Tasmota Rules → `tasmota/docs/docs/Rules.md`; Pi-hole unbound guide → `pi-hole/docs/docs/guides/dns/unbound.md`; WLED effects → `wled/WLED/wled00/FX*.cpp`; Homepage widgets → `gethomepage/homepage/src/widgets`; Coolify services → `coollabsio/coolify/templates/service-templates.json`; and the two GitHub-wiki rows (`shattered-pixel-dungeon-wiki`, `pixel-dungeon-wiki`) → their `has_wiki=true` parent repos.
- **Existing separate repos with a different name (5 rows)** — `teeworlds/maps` → `teeworlds/teeworlds-maps` ("Official teeworlds maps"), `ddnet/maps` → `ddnet/ddnet-maps`, `crawl/crawl-tiles` → `crawl/tiles`, `streetsidesoftware/code-spell-checker` → `streetsidesoftware/vscode-spell-checker` (the repo behind the "Code Spell Checker" extension), `mtytel/helm-presets` → `mtytel/helm_patches` (author's own "Synth patches for Helm").
- Two rows deserve a reviewer's eye because they rest on a name variant, not an exact name: **79** `devcontainers/feat` → `devcontainers/features` (truncated name; it is the only matching repo in that 13-repo org) and **92** `streetsidesoftware/code-spell-checker` → `streetsidesoftware/vscode-spell-checker`. Both are marked `medium`.

## no-github (project exists, just not on GitHub)

| num | listed as | official home | why |
|---|---|---|---|
| 48 | `gitea/act_runner` | https://gitea.com/gitea/act_runner | Gitea's runner is hosted on Gitea's own forge (gitea.com); the GitHub 'gitea' account has 0 repos and the GitHub org is go-gitea. |
| 49 | `forgejo/runner` | https://codeberg.org/forgejo/runner | Forgejo (and its runner) are hosted on Codeberg; the forgejo GitHub org only holds migration test repos. |
| 70 | `devsense/phptools-vscode` | https://marketplace.visualstudio.com/items?itemName=DEVSENSE.phptools-vscode | PHP Tools for VS Code is a commercial closed-source extension; the DEVSENSE org publishes only docs (phptools-docs) and samples. |
| 84 | `snowflakedb/vscode-ext` | https://marketplace.visualstudio.com/items?itemName=snowflake.snowflake-vsc | The Snowflake VS Code extension is closed-source and distributed via the Marketplace; the snowflakedb org has no vscode-ext repo. |
| 269 | `excalidraw/excalidraw-plus` | https://plus.excalidraw.com | Excalidraw+ is the commercial hosted Excalidraw product; no OSS repo (the open source app is excalidraw/excalidraw). |
| 277 | `inkscape/extensions` | https://gitlab.com/inkscape/extensions | Inkscape's extension repository is on GitLab; the GitHub inkscape org only mirrors inkscape/lib2geom. |
| 365 | `machin3tools/docs` | https://machin3.io/MACHIN3tools/docs/ | MACHIN3tools is a paid closed-source Blender addon documented on machin3.io; there is no machin3tools GitHub user/org with repos. |
| 366 | `machin3tools/HardOps-docs` | https://hardops-manual.readthedocs.io | Hard Ops is a paid closed-source Blender addon; its manual is published on Read the Docs (also mis-attributed to the machin3tools owner in the list). |
| 368 | `machin3tools/DECALmachine-docs` | https://machin3.io/DECALmachine/docs/ | DECALmachine is a paid closed-source Blender addon documented on machin3.io. |
| 369 | `machin3tools/MESHmachine-docs` | https://machin3.io/MESHmachine/docs/ | MESHmachine is a paid closed-source Blender addon documented on machin3.io. |
| 371 | `poliigon/material-converter` | https://poliigon.com | Poliigon's Material Converter is a commercial addon for Blender/Unity; the poliigon GitHub org publishes no repos. |
| 376 | `kenneyNL/assets` | https://kenney.nl/assets | Kenney's game assets are published as CC0 downloads on kenney.nl/assets, not in a GitHub repo (his GitHub account holds starter kits/tools only). |
| 398 | `collabora/monado-docs` | https://gitlab.freedesktop.org/monado/monado | Monado (OpenXR runtime) and its docs live on freedesktop.org GitLab; collabora's GitHub org has no monado repo. |
| 428 | `SquareLineUp/examples` | https://squareline.io | SquareLine Studio is a commercial closed-source GUI editor; its GitHub org ships board support/docs only, no examples repo. |

Note on the Blender-addon cluster (365, 366, 368, 369, 367): the list prefixes Hard Ops / DECALmachine / MESHmachine with the `machin3tools/` owner, but they are three different commercial products from different authors. Each got its own correct home; none was mapped to a random GitHub repo.

## Unresolved (59 rows)

| num | listed as | why | nearest candidates (not accepted) |
|---|---|---|---|
| 88 | `rangav/thunder-client-samples` | No repo named thunder-client-samples exists on GitHub; Thunder Client docs/samples live in its support repo. | `thunderclient/thunder-client-support` |
| 121 | `jose-elias-alvarez/null-ls.nvim` | jose-elias-alvarez/null-ls.nvim was deleted from GitHub (owner now has only obsidian-hub); none-ls.nvim is a community fork, not the same project. | `nvimtools/none-ls.nvim` |
| 249 | `Kotlin/kotlin-multiplatform-samples` | Kotlin (JetBrains) org has no kotlin-multiplatform-samples repo; android/kotlin-multiplatform-samples is a different project (AndroidX KMP samples). | `android/kotlin-multiplatform-samples` |
| 257 | `getferdi/ferdi` | getferdi/ferdi no longer exists (getferdi org keeps only archived forks); ferdium/ferdium-app is a community fork/continuation, not an official rename. | `ferdium/ferdium-app` |
| 268 | `toeveryone/AFFiNE-Blocks` | Owner 'toeveryone' does not exist; toeverything has no AFFiNE-Blocks repo (BlockSuite is the block toolkit but a different named project). | `toeverything/blocksuite`, `toeverything/AFFiNE` |
| 270 | `tldraw/vscode` | tldraw org has no VS Code repo (tldraw/tldraw-office and the Obsidian plugin exist, but no tldraw/vscode). | `tldraw/obsidian-plugin`, `tldraw/tldraw-office` |
| 272 | `jgraph/drawio-viewer` | jgraph org has no drawio-viewer repo; the viewer is built inside jgraph/drawio/drawio-tools, not published as its own project. | `jgraph/drawio`, `jgraph/drawio-tools` |
| 275 | `KDE/krita-plugin-gmic` | KDE's GitHub org is a partial mirror without krita-plugin-gmic, and G'MIC-Qt's source tree has no Krita host (src/Host = 8bf, Gimp, PaintDotNet, None) - target not verifiable. | `GreycLab/gmic-qt` |
| 276 | `kmkolasinski/gimp-dds` | No official gimp-dds repo; the GitHub hits are Google Code auto-exports (realh, sreejith-mohanan) and third-party forks. | `realh/gimp-dds`, `DarkStarSword/gimp-dds` |
| 278 | `scribusproject/scribus-scripts` | scribusproject org has no scribus-scripts repo (only scribus-tools/scribus-dev); community script repos belong to other owners. | `outilslibresalternatifs/scribus-scripts`, `scribusproject/scribus-tools` |
| 280 | `LMMS/lmms-sharing-platform` | LMMS org has no lmms-sharing-platform repo; lukas-w/lsp2 is one person's implementation, not an official LMMS project repo. | `lukas-w/lsp2` |
| 283 | `Yoshimi/yoshimi-patches` | Yoshimi org has only yoshimi, yoshimi-doc and the website - no yoshimi-patches repo. | `Yoshimi/yoshimi`, `Yoshimi/yoshimi-doc` |
| 284 | `surge-synthesizer/surge-patches` | No surge-patches repo in the org; Surge factory patches ship inside surge/surge-extra-content, and the GitHub hits are personal collections. | `surge-synthesizer/surge-extra-content`, `surge-synthesizer/surge` |
| 287 | `TheWaveWarden/odin2-patches` | No odin2-patches repo exists in TheWaveWarden's account (patches ship inside TheWaveWarden/odin2). | `TheWaveWarden/odin2` |
| 288 | `mtytel/vital-presets` | No mtytel/vital-presets repo; the GitHub hits are third-party preset collections. | `mtytel/vital`, `Miserlou/VitalPresets` |
| 290 | `BespokeSynth/BespokeSynth-Patches` | BespokeSynth org has only BespokeSynth and BespokeSynthDocs - no separate patches repo. | `BespokeSynth/BespokeSynth`, `fredericlb/BespokeSynthPatches` |
| 293 | `Qirky/FoxDot-Samples` | No FoxDot-Samples repo; sample content ships with FoxDot itself (only Qirky/FoxDot-Worksheet is close). | `Qirky/FoxDot`, `Qirky/FoxDot-Worksheet` |
| 294 | `hundredrabbits/Orca-examples` | hundredrabbits has no Orca-examples repo; examples are inside hundredrabbits/Orca. | `hundredrabbits/Orca` |
| 295 | `ojack/hydra-patterns` | ojack has no hydra-patterns repo (hydro examples live in ojack/hydra); other hits are unrelated forks/collections. | `ojack/hydra` |
| 296 | `processing/p5.js-sketches` | processing org has no p5.js-sketches repo; the hits are third-party sketch collections. | `processing/p5.js`, `processing/p5.js-web-editor` |
| 299 | `polycode/examples` | polycode is an unrelated GitHub user; Polycode's real repo is not under that owner and could not be verified via API. | — |
| 304 | `Unity-Technologies/Reflect-Samples` | Unity-Technologies has no Reflect-Samples repo (only Reflect-Extensions, and Unity Reflect was discontinued). | `Unity-Technologies/Reflect-Extensions` |
| 316 | `FyroxEngine/Fyrox-examples` | FyroxEngine org has Fyrox-demo-projects and Fyrox-tutorials but no Fyrox-examples repo. | `FyroxEngine/Fyrox-demo-projects`, `FyroxEngine/Fyrox-tutorials` |
| 318 | `PhaserEditor2D/starter-template` | PhaserEditor2D publishes many starter-template-* repos but no plain starter-template repo. | `PhaserEditor2D/starter-template-basic-javascript`, `PhaserEditor2D/starter-template-basic-typescript` |
| 319 | `love2d/love-samples` | love2d org has 9 repos and none is love-samples; the GitHub hits are community repos. | `miko/Love2d-samples` |
| 322 | `ConstructCommunity/construct-community` | ConstructCommunity org has only awesome-construct and alfred-botler. | `ConstructCommunity/awesome-construct` |
| 323 | `rpgexpand/rpg-maker-mv-corescript` | Owner rpgexpand does not exist; RPG Maker MV core scripts are shipped with the commercial engine, no upstream repo found. | — |
| 324 | `renpy/renpy-cookbook` | renpy org has no renpy-cookbook repo (the cookbook is a documentation page, not a repo). | `renpy/renpy` |
| 329 | `adventure-creator/demo` | Owner adventure-creator does not exist and the hits are unrelated demo repos. | — |
| 330 | `OpenRA/OpenRA-Maps` | OpenRA org has no OpenRA-Maps repo (custom maps live in OpenRA/OpenRA-Resources). | `OpenRA/OpenRA-Resources` |
| 331 | `Anuken/Mindustry-Logic-Docs` | Anuken has no Mindustry-Logic-Docs repo (logic docs live in the Mindustry wiki). | `Anuken/Mindustry` |
| 334 | `angband/angband-variants` | angband org has no angband-variants repo; angband/v4 is an experimental branch, not a variants collection. | `angband/angband`, `angband/v4` |
| 336 | `tmewett/Brogue-seeds` | tmewett has no Brogue-seeds repo; the hits are other users' seed tools. | `regmtait/Brogue-seeds` |
| 339 | `tobspr/shapez.io-mods` | tobspr has no shapez.io-mods repo; the hits are community mod lists under other owners. | `DJ1TJOO/shapez.io-mods`, `WaffleDevs/shapez.io-mods` |
| 340 | `OpenLoco/objects` | OpenLoco org has no objects repo (OpenLoco/ObjectEditor and OpenGraphics exist instead). | `OpenLoco/ObjectEditor`, `OpenLoco/OpenGraphics` |
| 342 | `simutrans/paksets` | simutrans has many individual pakset repos but no aggregated paksets repo. | `simutrans/pak128`, `simutrans/pak96.comic` |
| 343 | `speed-dreams/tracks` | Owner speed-dreams does not exist on GitHub; Speed Dreams' sources/tracks are hosted on SourceForge. | — |
| 344 | `trigger-rally/tracks` | Owner trigger-rally does not exist on GitHub; Trigger Rally's data lives on SourceForge/other hosts. | — |
| 345 | `warmux/data` | warmux org/user has one unrelated repo (DnsConf); Warmux sources are not on GitHub. | — |
| 350 | `sauerbraten/maps` | sauerbraten is an unrelated Go-developer user account; Cube 2 maps are not published in a GitHub maps repo. | `sauerbraten/genserverogz` |
| 358 | `Rigify/rigify-metarigs` | Rigify is part of Blender (and the GitHub 'Rigify' user is unrelated); no rigify-metarigs repo exists. | — |
| 360 | `makehumancommunity/makehuman-assets` | makehumancommunity has no makehuman-assets repo (only communityassets-wip and asset plugins). | `makehumancommunity/communityassets-wip` |
| 367 | `cgthoughts/fluent-docs` | CGThoughts has one unrelated repo (a BlendLuxCore fork); Fluent is a paid Blender addon with docs on its own site - no public repo could be verified. | `CGThoughts/BlendLuxCore` |
| 372 | `quixel/bridge-plugin` | quixel has two differently named Bridge plugin sample repos and no bridge-plugin repo, so the row is ambiguous. | `Quixel/Bridge-Python-Plugin`, `Quixel/Bridge-C-Sharp-Plugin` |
| 374 | `AmbientCG/Gallery` | Owner AmbientCG does not exist on GitHub; ambientCG assets are distributed from ambientcg.com, not a gallery repo. | — |
| 375 | `OpenGameArt/api` | OpenGameArt org has theme/bot repos but no api repo (the OGA site API is not published separately). | `OpenGameArt/OGA2-Modules`, `OpenGameArt/OpenGameArt-OGA3-Theme` |
| 378 | `GDevelopApp/game-jam` | GDevelopApp org has examples/tutorials/extensions repos but no game-jam repo (jams run on itch.io). | `GDevelopApp/GDevelop-examples` |
| 379 | `godotengine/godot-shaders` | godotengine org has no godot-shaders repo; shader demos live in godot-demo-projects, and the popular godot-shaders repo is GDQuest's. | `gdquest-demos/godot-shaders`, `godotengine/godot-demo-projects` |
| 384 | `FyroxEngine/book` | FyroxEngine org has no book repo (the Fyrox book is hosted separately from the org's 4 repos). | `FyroxEngine/Fyrox`, `FyroxEngine/Fyrox-demo-projects` |
| 385 | `phaserjs/plugins` | phaserjs has no plugins repo (phaser-ce-plugins is for Phaser CE; plugin-template is a single template). | `phaserjs/phaser-ce-plugins`, `phaserjs/plugin-template` |
| 389 | `playcanvas/engine-samples` | playcanvas has no engine-samples repo; examples live in playcanvas/engine and are deployed as playcanvas.github.io - not the same named project. | `playcanvas/engine`, `playcanvas/playcanvas.github.io` |
| 391 | `mrdoob/three.js-shaders` | mrdoob has no three.js-shaders repo; shaders are examples inside mrdoob/three.js. | `mrdoob/three.js` |
| 393 | `Tresjs/docs` | Tresjs org has no docs repo (docs are generated from Tresjs/tresjs.org and the packages' READMEs). | `Tresjs/tresjs.org`, `Tresjs/tres` |
| 397 | `StereoKit/StereoKit-Samples` | StereoKit org has no StereoKit-Samples repo (only per-feature tutorial repos and templates). | `StereoKit/StereoKit.Templates`, `StereoKit/StereoKit-PaintTutorial` |
| 400 | `galister/docs` | galister has no docs repo; his ALVR-related docs live in wlx-overlay-x/ALVR forks. | `galister/wlx-overlay-x`, `alvr-org/ALVR` |
| 442 | `cloudron-io/wishlist` | cloudron-io has 129 repos and no wishlist repo; app wishlist is a Cloudron forum/site feature. | — |
| 445 | `dokku/awesome-dokku` | dokku org has no awesome-dokku repo; the only awesome-list hit belongs to another owner. | `kot-behemoth/awesome-dokku` |
| 448 | `homarr-labs/apps` | homarr-labs has no apps repo (integrations live inside homarr-labs/homarr and dashboard-icons). | `homarr-labs/homarr`, `homarr-labs/dashboard-icons` |
| 449 | `Lissy93/icons` | Lissy93 has no icons repo (only lissy93/simple-icons, a fork-style SVG icon set, and Dashy). | `lissy93/simple-icons`, `lissy93/dashy` |

Pattern behind most unresolved rows: the 650-row list is largely generated. A big share of the num ≤ 450 slice names repos that **never existed on GitHub** (e.g. `warmux/data`, `speed-dreams/tracks`, `trigger-rally/tracks`, `sauerbraten/maps`, `adventure-creator/demo` have owners that do not exist; `renpy/renpy-cookbook`, `Anuken/Mindustry-Logic-Docs`, `OpenRA/OpenRA-Maps`, `phaserjs/plugins`, `godotengine/godot-shaders` name assets that live in wikis/other repos). Mapping those to lookalike repos would have been invention, so they stay unresolved.

## Data notes

- `aliases[*]` carries every field of the requested shape **plus `stars`** (resolution rule 5 asks for stargazers, which the shape did not list). Drop the extra key if a downstream schema is strict.
- Rows covered are exactly the `num <= 450` keys of `empire_batch_650d_aliases.json → unresolved`; the 114 numbers are listed in `rows_covered`.
- GitHub API usage: authenticated, ~310 calls (repo lookups, owner listings, search, contents probes). No web search was used for facts the API could settle; only the non-GitHub homes were checked over HTTP (kenney.nl/assets, machin3.io docs, hardops-manual.readthedocs.io, squareline.io, plus.excalidraw.com, the VS Code Marketplace pages all returned HTTP 200).
- No file outside these two outputs was modified; scratch scripts live in `_tmp_resolver_a/`.
