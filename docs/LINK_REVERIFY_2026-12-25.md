# Missing-link re-verify — 2026-12-25

`docs/EMPIRE_STATUS.md` kehti thi: links **ok 16614 / 16786 · missing 172**.
Aaj `link_status: missing` rows ko live upstream (GitHub/GitLab) par dobara check
kiya — kai purane status stale nikle.

## Tooling

- `scripts/reverify_missing_links.py` — targets = manifest rows with
  `link_status: missing` minus mirrorless rows; HEAD (GET fallback), 8 workers;
  writes verdict ledger `repo_sync/state/link_reverify_20261225.json`;
  `--apply` updates `brain/data/empire_specs.json` (atomic tmp+replace, backup
  `repo_sync/state/backups/empire_specs_20261225_115340.json`).
- Mirrorless rows skipped by contract: list 650 ×31 + list 948 ×28 (flag `m`,
  official source off-GitHub, `link_status: missing` asserted by
  `test_mirrorless_rows_say_so` in the 650/948 batch tests).
- `scripts/find_missing_link_candidates.py` — GitHub Search API (quota-aware,
  resumable cache) + HEAD-validated candidates for the still-missing rows →
  hints only (`brain/data/missing_link_candidates_20261225.json`), manifest
  untouched. 96/96 names searched; 47 slugs have exact-name candidates, 15
  high-confidence renames — see `docs/MISSING_LINK_CANDIDATES_2026-12-25.md`.

## Result — 113 genuine targets

| verdict | rows |
|---|---|
| ok (2xx, stale `missing`) | **16** |
| redirect (owner rename) | **1** |
| missing (still 404) | 96 |

Manifest after apply: **missing 172 → 155** · ok **16614 → 16630** ·
redirect 56 → 57. `EMPIRE_STATUS.md` refreshed: **ok 16630 / 16785 · missing 155**.

### Fixed (17)

- `basecamp/handbook`, `bespokelabs/curator`, `coastalcph/lex-glue`,
  `corca-ai/awesome-llm-security`, `crewAIInc/crewAI-examples`,
  `datawhalechina/all-in-rag`, `HazyResearch/legalbench`,
  `langchain-ai/rag-from-scratch`, `lballabio/QuantLib`,
  `lukasz-madon/awesome-remote-job`, `OpenMolcas/OpenMolcas`,
  `OWASP/samm`, `Paitesanshi/LLM-Agent-Survey`, `ripienaar/free-for-dev`,
  `spdx/license-list-data`, `tldrsec/prompt-injection-defenses` — HTTP 200.
- redirect: `TheAtticusProject/cuad` → `https://github.com/The-Atticus-Project/cuad`
  (`canonical_url` set).

### Still missing (96) — 404 on 2026-12-25

Breakdown: list 650F **86**, list 1000 **5**, list 905 **2**, list 547 **2**,
anchor-less **1**.

- `cozo-org/cozo`, `LappleApple/awesome-leading-and-managing`,
  `orcasecurity-research/AI-Goat`, `ryanburgess/engineering-management`,
  `twopirllc/pandas-ta` (1000)
- `dfm/corner`, `Tiledesk/tiledesk-server` (547)
- `BookedScheduler/booked`, `prosody/prosody` (905)
- `etched-ai/open-oasis`
- 650F (86): `adenvt/gronx`, `algesten/ureq-extra`, `apache/jmeter-testing`,
  `apache/pinot-java`, `apache/superset-helm`, `appwrite/sdk-for-javascript`,
  `aquasecurity/kube-bench-extra`, `aquasecurity/trivy-operator-extra`,
  `assetnote/wordlists-extra`, `auth0/auth0-spring-mvc`,
  `autonoML/auton-survival`, `braintree/braintree-android`,
  `bridgecrewio/checkov-extra`, `calcom/cal.com-extra`, `chatwoot/chatwoot-extra`,
  `clap-rs/clap_complete`, `coleifer/django-huey`, `cypress-io/cypress-testing`,
  `danielmiessler/SecLists-extra`, `espocrm/espocrm-extra`,
  `FairwindsOps/goldilocks-extra`, `FairwindsOps/polaris-extra`,
  `fbdesignpro/sweetviz-extra`, `fereidani/daggy`, `frappe/erpnext-extra`,
  `frappe/hrms-extra`, `go-co-op/gocron-extra`, `go-gorm/driver-postgres`,
  `go-playground/validator-extra`, `gpbl/react-day-picker-utils`,
  `infobip/infobip-api-node-client`, `jestjs/jest-testing`,
  `JetBrains/Exposed-sample`, `ktorio/ktor-client`, `ktorio/ktor-server`,
  `kubescape/kubescape-extra`, `listmonk/listmonk`, `listmonk/listmonk-extra`,
  `locust/locust-testing`, `loldrivers/loldrivers`, `lux-org/lux-extra`,
  `man-group/dtale-extra`, `marqeta/marqeta-node`, `mautic/mautic-extra`,
  `meinheld/meinheld`, `messagebird/messagebird-go`,
  `microsoft/playwright-testing`, `mollie/mollie-api-go`,
  `naskio/nestjs-typeorm-paginate`, `nestjs/apollo`, `nhost/dashboard`,
  `OCA/server-ux-odoo`, `OCA/stock-odoo`, `openzipkin/zipkin-python`,
  `passlib/passlib`, `paypal/PayPal-node-SDK`, `pentacent/keila-extra`,
  `pocketbase/jsvm`, `pretix/pretix-extra`, `prisma/adapter-pg`,
  `prisma/extension-accelerate`, `project-flogo/flogo`,
  `quantumblacklabs/causalnex`, `rbatis/rbatis-example`, `redis/redis-stack`,
  `samber/lo-extra`, `SeleniumHQ/selenium-testing`, `SnafflerTeam/Snaffler`,
  `snapview/tokio-tungstenite-extra`, `sodadata/soda-extra`,
  `storybookjs/storybook-testing`, `supabase/docs`, `tenable/terrascan-extra`,
  `tiagopeixoto/graph-tool`, `tokio-rs/axum-extra`, `tokio-rs/tokio-util`,
  `twentyhq/twenty-extra`, `unionai-oss/pandera-extra`, `vercel/og`,
  `vercel/postgres`, `vitest-dev/vitest-testing`, `waylonflinn/beautifulsoup`,
  `weaviate/weaviate-ts-client`, `withyoyo/yoyo`,
  `ydataai/ydata-profiling-extra`, `zammad/zammad-extra`.

Note: many 650F slugs carry synthetic `-extra`/`-testing` suffixes
(`samber/lo-extra`, `tokio-rs/axum-extra`, …) — the base upstream repo exists,
the slug itself does not. Repair is a Hassan decision (slug = tool identity).

## Checks

- batch tests `test_empire_batch_650`, `_948`, `_1000`, `_547`, `_905`: **119/119 OK**.
- `python scripts/verify.py --allow-onedrive`: **GREEN** — 35,881 tools, 0
  unavailable, 20/20 resilience, empire 17,853 rows / 1,169 ops / 0 failing.
