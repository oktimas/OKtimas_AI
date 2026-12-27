# EMPIRE 650D — Batch B resolver report (rows 451-650)

Generated: 2026-12-10T16:13:30Z  |  list: `brain/data/empire_user_list_650d.txt`  |  scope: rows 451-650 (200 rows)

## Counts

| bucket | rows |
|---|---|
| rows in scope (num >= 451) | 200 |
| of those, 404 rows that needed work | 86 |
| of those, already resolving (left untouched) | 114 |
| rows actually decided (`rows_covered`) | 89 |
| **aliases** (verified real repo) | **73** |
| of which rows that were **not** 404 (stale rename slugs 509/573/616) | 3 |
| **no-github** (official home recorded) | **4** |
| **unresolved** (left alone, no guessing) | **12** |

Every alias slug was re-checked with `GET /repos/<slug>` at generation time (license / size_kb / archived / default_branch / stars come from that response).
A second cache-bypassing pass over all 73 slugs returned 200 for every one, with identical license/archived/default_branch values; only `size_kb` drifted by a few KB on 7 actively-pushed repos, so `size_kb` is a point-in-time snapshot.
Each alias entry also carries a `stars` field (rule 5 asks for stargazers; the key matches the sibling `empire_batch_650d_manual_a.json`).

### How the mappings were found

- **org-listing**: 7
- **search**: 16
- **subpath-parent**: 45
- **monorepo**: 1
- **rename**: 4

## Interesting mappings

- 460 `aztfm/terraform-azurerm-caf` -> `aztfmod/terraform-azurerm-caf` — the listed owner is a real but different org (12 single-resource modules); the CAF supermodule is `aztfmod`.
- 468 `artifacthub/hub-charts` -> `artifacthub/helm-charts` — the org's chart repository holds `artifact-hub-*.tgz` + index; there is no `hub-charts`.
- 481/482/483/523/525 chart rows -> chart dirs inside the project repos — `kubernetes/autoscaler` (cluster-autoscaler/charts + vertical-pod-autoscaler/charts), `kubernetes-sigs/descheduler` (charts/descheduler), `kubernetes-sigs/metrics-server` (charts/metrics-server), `kubernetes-sigs/external-dns` (charts/external-dns), `cert-manager/trust-manager` (deploy/charts/trust-manager).
- 522 `bitnami-labs/sealed-secrets-charts` -> `bitnami/sealed-secrets` — `bitnami-labs` now has **0 public repos** (everything moved to `bitnami`); the chart is in-repo at `helm/sealed-secrets`.
- 520 `stakater/application-charts` -> `stakater/application` — the Application helm chart is published from that repo (chart under `application/`); `stakater/helm-charts` is only a fork.
- 647 `vendure-ecommerce/admin-ui-demo` -> `vendurehq/vendure` — `vendure-ecommerce` holds only `.github` now; the admin UI is `packages/admin-ui` in the `vendurehq` monorepo.
- 581 `Cyb3rWard0g/mordor-datasets` -> `OTRF/Security-Datasets` — Mordor datasets moved to the OTRF org under the new name 'Re-play Security Events'. HELK, by contrast, is still at `Cyb3rWard0g/HELK`.
- 578 `ericconrad/DeepBluePS` -> `sans-blue-team/DeepBlueCLI` — `ericconrad/DeepBlueCLI` and any `DeepBluePS` repo are gone; the tool lives under the SANS blue-team org.
- 587 `Gekkio/ghidra-gameboy` -> `Gekkio/GhidraBoy` — same author, the Game Boy extension for Ghidra (archived).
- 597 `google/stenographer-docs` -> `google/stenographer` — docs are the README/DESIGN/INSTALL of the project repo (parent mapping).
- 594 `brimdata/zed-docs` -> `superdb/super` (requested slug `brimdata/zed`) — the project renamed Zed -> SuperDB, so `brimdata/zed` now redirects to `superdb/super`; `zed-docs-site` is only the Docusaurus shell while the documentation content lives in the project repo (`book/`).
- 577 `WithSecureLabs/chainsaw-rules` -> `WithSecureOpenSource/chainsaw` — same repo the org renamed to `WithSecureOpenSource`; the detection rules are `rules/` inside it.
- 490 `cilium/policy-examples` -> `cilium/networkpolicy` — archived but real: the repo holds `egress-fqdn.yaml`, `cross-namespace.yaml` and `tutorials/`.
- 509/573/616 — rows that already resolved but whose listed slug is a stale rename (`nginxinc` -> `nginx`, `center-for-threat-informed-defense` -> `mitre-attack`, `hugo-toha` -> `hugo-themes`). Recorded for completeness.
- `grafana/loki-canary` (528) — not aliased: the listed slug still resolves (it redirects to an archived `grafana-cold-storage` mirror) while the canary itself ships from `grafana/loki` (`cmd/loki-canary`, `pkg/canary`). Row was not 404, so it was left untouched.

`rows_covered` lists the 89 rows this file decides: the 86 404 rows of rows 451-650 plus 3 rows that already resolved but whose listed slug is a stale rename (509/573/616). The three buckets partition `rows_covered` exactly, mirroring `empire_batch_650d_manual_a.json`.

## Aliases (accepted)

| num | listed as | resolved slug | how | conf | stars | license | size_kb | archived |
|---|---|---|---|---|---|---|---|---|
| 460 | `aztfm/terraform-azurerm-caf` | `aztfmod/terraform-azurerm-caf` | search | high | 588 | MIT | 9506 | no |
| 462 | `gruntwork-io/terratest-examples` | `gruntwork-io/terratest` | subpath-parent | high | 7998 | Apache-2.0 | 33020 | no |
| 463 | `bridgecrewio/checkov-examples` | `bridgecrewio/checkov` | subpath-parent | medium | 9213 | Apache-2.0 | 98215 | no |
| 464 | `infracost/examples` | `infracost/infracost` | subpath-parent | high | 12645 | Apache-2.0 | 18957 | no |
| 466 | `aquasecurity/tfsec-custom-checks` | `aquasecurity/tfsec` | subpath-parent | high | 7057 | MIT | 121755 | no |
| 468 | `artifacthub/hub-charts` | `artifacthub/helm-charts` | org-listing | high | 16 | NOASSERTION | 3454 | no |
| 472 | `fluxcd/flux2-helm` | `fluxcd/flux2-kustomize-helm-example` | search | medium | 1307 | Apache-2.0 | 516 | no |
| 475 | `kubernetes/ingress-nginx-custom-errors` | `kubernetes/ingress-nginx` | subpath-parent | high | 19423 | Apache-2.0 | 151328 | yes |
| 476 | `projectcontour/examples` | `projectcontour/contour` | subpath-parent | high | 3975 | Apache-2.0 | 39249 | no |
| 477 | `cilium/cilium-cli-install` | `cilium/cilium-cli` | org-listing | high | 614 | Apache-2.0 | 135049 | no |
| 478 | `projectcalico/policies` | `projectcalico/calico` | subpath-parent | medium | 7446 | Apache-2.0 | 429512 | no |
| 479 | `kedacore/scalers` | `kedacore/keda` | monorepo | high | 10768 | Apache-2.0 | 106470 | no |
| 480 | `aws/karpenter-examples` | `aws/karpenter-provider-aws` | subpath-parent | high | 7740 | Apache-2.0 | 44875 | no |
| 481 | `kubernetes/autoscaler-charts` | `kubernetes/autoscaler` | subpath-parent | high | 9018 | Apache-2.0 | 274517 | no |
| 482 | `kubernetes-sigs/descheduler-helm` | `kubernetes-sigs/descheduler` | subpath-parent | high | 5595 | Apache-2.0 | 114776 | no |
| 483 | `kubernetes-sigs/metrics-server-charts` | `kubernetes-sigs/metrics-server` | subpath-parent | high | 6808 | Apache-2.0 | 13583 | no |
| 488 | `kubewarden/policies-rust` | `kubewarden/policies` | subpath-parent | high | 6 | Apache-2.0 | 25019 | no |
| 490 | `cilium/policy-examples` | `cilium/networkpolicy` | search | medium | 2 | Apache-2.0 | 12 | yes |
| 492 | `open-policy-agent/conftest-examples` | `open-policy-agent/conftest` | subpath-parent | high | 3313 | NOASSERTION | 4996 | no |
| 496 | `sigstore/cosign-examples` | `sigstore/cosign` | subpath-parent | medium | 6515 | Apache-2.0 | 27735 | no |
| 497 | `sigstore/fulcio-examples` | `sigstore/fulcio` | subpath-parent | medium | 906 | Apache-2.0 | 14058 | no |
| 499 | `sigstore/gitsign-demo` | `sigstore/gitsign` | subpath-parent | medium | 1141 | NOASSERTION | 4020 | no |
| 509 | `nginxinc/nginx-prometheus-exporter` | `nginx/nginx-prometheus-exporter` | rename | high | 2029 | Apache-2.0 | 5464 | no |
| 515 | `prometheus-community/etcd_exporter` | `fabxc/etcd_exporter` | search | medium | 7 | Apache-2.0 | 276 | yes |
| 520 | `stakater/application-charts` | `stakater/application` | org-listing | high | 399 | MIT | 1200 | no |
| 522 | `bitnami-labs/sealed-secrets-charts` | `bitnami/sealed-secrets` | subpath-parent | high | 9377 | Apache-2.0 | 43119 | no |
| 523 | `kubernetes-sigs/external-dns-charts` | `kubernetes-sigs/external-dns` | subpath-parent | high | 9183 | Apache-2.0 | 81244 | no |
| 525 | `cert-manager/trust-manager-charts` | `cert-manager/trust-manager` | subpath-parent | high | 412 | Apache-2.0 | 3503 | no |
| 527 | `grafana/pyroscope-app` | `grafana/pyroscope` | subpath-parent | medium | 11755 | AGPL-3.0 | 256634 | no |
| 529 | `grafana/tempo-vulture` | `grafana/tempo` | subpath-parent | high | 5616 | AGPL-3.0 | 235712 | no |
| 531 | `grafana/alloy-examples` | `grafana/alloy` | subpath-parent | high | 3744 | Apache-2.0 | 173452 | no |
| 536 | `fluent/fluent-bit-plugins` | `fluent/fluent-bit` | subpath-parent | high | 8229 | Apache-2.0 | 170277 | no |
| 541 | `highlight/e2e` | `highlight/highlight` | subpath-parent | medium | 9400 | NOASSERTION | 623081 | no |
| 542 | `uptrace/examples-go` | `uptrace/examples` | org-listing | medium | 0 | NOASSERTION | 319 | no |
| 558 | `owasp-amass/config` | `owasp-amass/amass` | subpath-parent | high | 15621 | NOASSERTION | 398576 | no |
| 567 | `mandiant/flare-floss-strings` | `mandiant/flare-floss` | search | high | 4262 | Apache-2.0 | 26028 | no |
| 569 | `mandiant/speakeasy-emulator` | `mandiant/speakeasy` | search | high | 2164 | MIT | 10056 | no |
| 573 | `center-for-threat-informed-defense/attack-workbench-frontend` | `mitre-attack/attack-workbench-frontend` | rename | high | 450 | Apache-2.0 | 15969 | no |
| 575 | `SigmaHQ/sigma-converter` | `SigmaHQ/pySigma` | search | high | 622 | LGPL-2.1 | 3709 | no |
| 577 | `WithSecureLabs/chainsaw-rules` | `WithSecureOpenSource/chainsaw` | subpath-parent | high | 3773 | GPL-3.0 | 16913 | no |
| 578 | `ericconrad/DeepBluePS` | `sans-blue-team/DeepBlueCLI` | search | medium | 2462 | GPL-3.0 | 5939 | no |
| 579 | `olafhartong/sysmon-community-guide` | `trustedsec/SysmonCommunityGuide` | search | medium | 1456 | NOASSERTION | 28770 | no |
| 580 | `Cyb3rWard0g/HELK-docker` | `Cyb3rWard0g/HELK` | subpath-parent | high | 3936 | GPL-3.0 | 1221968 | no |
| 581 | `Cyb3rWard0g/mordor-datasets` | `OTRF/Security-Datasets` | rename | medium | 1862 | MIT | 829918 | no |
| 582 | `mandiant/ShimCacheParser-py` | `mandiant/ShimCacheParser` | search | high | 277 | Apache-2.0 | 75 | yes |
| 584 | `hasherezade/hollows_hunter-tests` | `hasherezade/hollows_hunter` | subpath-parent | medium | 2452 | BSD-2-Clause | 17746 | no |
| 585 | `hasherezade/pe-sieve-rules` | `hasherezade/pe-sieve` | subpath-parent | medium | 3975 | BSD-2-Clause | 168152 | no |
| 587 | `Gekkio/ghidra-gameboy` | `Gekkio/GhidraBoy` | search | high | 287 | Apache-2.0 | 814 | yes |
| 588 | `ReFirmLabs/binwalk-api` | `ReFirmLabs/binwalk` | subpath-parent | high | 14782 | MIT | 53121 | no |
| 591 | `onekey-sec/unblob-tests` | `onekey-sec/unblob` | subpath-parent | high | 2677 | MIT | 9841 | no |
| 592 | `radareorg/radare2-books` | `radareorg/radare2-book` | search | high | 932 | CC-BY-SA-4.0 | 19254 | no |
| 594 | `brimdata/zed-docs` | `superdb/super` | subpath-parent | high | 1578 | NOASSERTION | 49528 | no |
| 595 | `cisagov/Malcolm-docker` | `cisagov/Malcolm` | subpath-parent | high | 2655 | NOASSERTION | 271165 | no |
| 596 | `arkime/arkime-viewer` | `arkime/arkime` | subpath-parent | high | 7616 | Apache-2.0 | 82569 | no |
| 597 | `google/stenographer-docs` | `google/stenographer` | subpath-parent | high | 1794 | Apache-2.0 | 598 | yes |
| 598 | `aquasecurity/tracee-rules-rego` | `aquasecurity/tracee` | subpath-parent | high | 4701 | Apache-2.0 | 211054 | no |
| 600 | `Shuffle/apps` | `Shuffle/Shuffle` | subpath-parent | high | 2514 | AGPL-3.0 | 65544 | no |
| 613 | `joomla/joomla-cms-libraries` | `joomla/joomla-cms` | subpath-parent | high | 5178 | GPL-2.0 | 353257 | no |
| 615 | `TryGhost/Admin-custom` | `TryGhost/Admin` | subpath-parent | medium | 630 | MIT | 64958 | yes |
| 616 | `hugo-toha/toha` | `hugo-themes/toha` | rename | high | 1248 | MIT | 54631 | no |
| 620 | `shuding/nextra-blog-theme` | `shuding/nextra-theme-blog` | search | high | 13 | MIT | 71 | yes |
| 621 | `vuejs/vitepress-openapi` | `enzonotario/vitepress-openapi` | search | medium | 263 | MIT | 426528 | no |
| 622 | `squidfunk/mkdocs-material-examples` | `mkdocs-material/examples` | org-listing | high | 81 | MIT | 1530 | yes |
| 624 | `typst/hayagriva-styles` | `typst/hayagriva` | subpath-parent | high | 735 | Apache-2.0 | 3223 | no |
| 627 | `OpenAPITools/openapi-generator-templates` | `OpenAPITools/openapi-generator` | subpath-parent | high | 26899 | Apache-2.0 | 1030225 | no |
| 631 | `Redocly/cli-examples` | `Redocly/redocly-cli` | subpath-parent | medium | 1572 | MIT | 63417 | no |
| 639 | `hoppscotch/cli` | `hoppscotch/hopp-cli` | org-listing | high | 179 | MIT | 552 | yes |
| 640 | `Kong/insomnia-plugins` | `Kong/insomnia` | subpath-parent | medium | 40220 | Apache-2.0 | 170426 | no |
| 646 | `saleor/dashboard-demo` | `saleor/saleor-dashboard` | subpath-parent | medium | 1055 | BSD-3-Clause | 219405 | no |
| 647 | `vendure-ecommerce/admin-ui-demo` | `vendurehq/vendure` | subpath-parent | medium | 8647 | NOASSERTION | 230351 | no |
| 648 | `bagisto/rest-api-docs` | `bagisto/bagisto-docs` | org-listing | high | 50 | NOASSERTION | 133170 | no |
| 649 | `Sylius/Sylius-Standard-demo` | `Sylius/Sylius-Standard` | search | high | 279 | MIT | 21419 | no |
| 650 | `spree/starter-demo` | `spree/spree-starter` | search | high | 402 | MIT | 5923 | no |

## no-github (not on GitHub / closed source)

- **539** `Graylog2/graylog-contentpacks` — home: https://marketplace.graylog.org/  
  Graylog content packs are published on the Graylog Marketplace; the org has no contentpack repo
- **545** `BetterStackHQ/uptime-api` — home: https://betterstack.com/uptime  
  Better Stack Uptime API is a closed SaaS API; the org only ships SDKs/integrations
- **547** `glitchtip/helm-chart` — home: https://gitlab.com/glitchtip/glitchtip-helm-chart  
  GlitchTip lives on GitLab: the official helm chart repo is gitlab.com/glitchtip/glitchtip-helm-chart (GitHub org holds no chart)
- **593** `inetsim/docs` — home: https://www.inetsim.org/documentation.html  
  INetSim is distributed from inetsim.org; the GitHub org exists but has 0 public repos

## Unresolved (left alone on purpose)

- **484** `kubecost/reports` — no 'reports' repo (all 39 kubecost repos scanned; only kubecost/docs + kubecost/kubecost); 'Reports' is a product feature  
  candidates: `kubecost/kubecost`, `kubecost/docs`
- **485** `opencost/specs` — no 'specs' repo (all 13 opencost repos scanned); the closest artefact is opencost/bingen (storage format), not the named project  
  candidates: `opencost/opencost`, `opencost/bingen`
- **512** `traefik/mesh-exporter` — no exporter repo (all 66 traefik repos scanned); Traefik Mesh ships metrics via traefik/mesh + traefik/mesh-helm-chart  
  candidates: `traefik/mesh`, `traefik/mesh-helm-chart`
- **513** `envoyproxy/envoy-exporter` — no envoy-exporter repo (all 38 envoyproxy repos scanned); Envoy exposes stats natively, community exporters are third-party forks  
  candidates: `envoyproxy/envoy`, `loafoe/prometheus-envoy-exporter`
- **530** `grafana/mimir-gerrit` — no gerrit repo: org-scoped search 'org:grafana gerrit' is empty and the 400/524-repo listing has none; grafana/mimir is the Mimir project itself  
  candidates: `grafana/mimir`
- **543** `hyperdxio/clickhouse` — no clickhouse repo (all 40 hyperdxio repos scanned, only a clickhouse_exporter fork); ClickHouse/ClickHouse is a different project  
  candidates: `ClickHouse/ClickHouse`, `hyperdxio/clickhouse_exporter`
- **570** `redcanaryco/test-your-defenses` — no such repo in the redcanaryco org (33 repos scanned); 'test your defenses' is Atomic Red Team's tagline, not a repo  
  candidates: `redcanaryco/atomic-red-team`, `redcanaryco/AtomicTestHarnesses`, `redcanaryco/invoke-atomicredteam`
- **589** `craigz28/firmwalker-reports` — craigz28/firmwalker no longer exists (the account now has only 3 unrelated repos); only third-party forks remain  
  candidates: `zhibx/firmwalker_pro`, `Nop3z/firmwalkerPlusPlus`
- **634** `opticdev/changelog` — no changelog repo (all 11 opticdev repos scanned); opticdev/optic, where Optic's changelog feature lived, is archived  
  candidates: `opticdev/optic`, `opticdev/examples`
- **636** `fern-api/openapi-starter` — no openapi-starter repo (all 47 fern-api repos scanned; only docs-starter / express-starter / fastapi-starter / fern)  
  candidates: `fern-api/fern`, `fern-api/docs-starter`
- **638** `usebruno/collections` — no collections repo (all 38 usebruno repos scanned); collections are app data inside usebruno/bruno, not a repo  
  candidates: `usebruno/bruno`, `usebruno/github-rest-api-collection`
- **643** `stripe-samples/sample-store` — no sample-store repo (all 19 stripe-samples repos scanned); the closest official samples have different names  
  candidates: `stripe-samples/accept-a-payment`, `stripe-samples/checkout-one-time-payments`

## Method (short)

1. Split the 200 rows with `num >= 451`; 86 of them 404 on `GET /repos/`.
2. For each 404 row: canonical owner via `GET /users/<owner>`, full org listing via `GET /users/<owner>/repos` (up to 400 repos), then `GET /repos/<candidate>` for every candidate.
3. Parent/chart/collection mappings were *proven* with the git tree (`GET /repos/<slug>/git/trees/HEAD?recursive=1`) — the subpath listed in each `reason` really exists.
4. Nothing was accepted on a bare name match: an owner that is not the project's own org/author was rejected unless the project itself lives there (e.g. `trustedsec/SysmonCommunityGuide`, `sans-blue-team/DeepBlueCLI`).
5. `search/repositories` was only used as a hint source; the 422-prone `in:name` queries were replaced by plain terms.

