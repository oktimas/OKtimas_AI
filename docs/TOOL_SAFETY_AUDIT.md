# Tool safety audit — side-effect tools and their gates

_read-only measurement over brain.tool_registry.TOOLS; nothing was called_

## Summary

| metric | value |
|---|---|
| tools total | 29,453 |
| side-effect-named tools | 1,407 |
| … with an approval-ish param OR approval text | **70** |
| … **without any visible gate (review queue)** | **1337** |

## By risk bucket

| bucket | tools | ungated (review) |
|---|---|---|
| money | 193 | 183 |
| destructive | 331 | 328 |
| send | 259 | 225 |
| exec | 223 | 218 |
| write | 228 | 208 |
| system | 217 | 212 |

## Ungated review queue (money + destructive first)

### money — 183 tool(s)

| tool | params | desc |
|---|---|---|
| `ai_trader` | op, text, query, namespace, k | AI-Trader (unverified) bridge #4402: optional package/adapter + OKTIMAS memory.  |
| `akaunting_create_invoice` | data | akaunting helper: create an invoice. |
| `akaunting_list_invoices` | — | akaunting helper: list invoices. |
| `axelar_get_transfers` | limit | Axelarscan cross-chain transfers. |
| `b14_btcpayserver_btcpayserver_vault` | op, payment_rail_plan, ledger_post_plan, invoice_plan, reconciliation | BTCPay Vault [payments/562, no_license_file] — native ops: payment_rail_plan, le |
| `b14_gratipay_gratipay` | op, payment_rail_plan, ledger_post_plan, invoice_plan, reconciliation | Gratipay [payments/562, no_license_file] — native ops: payment_rail_plan, ledger |
| `b14_liberapay_liberapay` | op, payment_rail_plan, ledger_post_plan, invoice_plan, reconciliation | Liberapay [payments/562, no_license_file] — native ops: payment_rail_plan, ledge |
| `b14_openchargemap_ocm_api` | op, circuit_budget, forecast_plan, billing_meter, load_plan | OpenChargeMap API [energy/562, no_license_file] — native ops: circuit_budget, fo |
| `b14_openchargemap_ocm_system` | op, circuit_budget, forecast_plan, billing_meter, load_plan | OpenChargeMap System [energy/562, MIT] — native ops: circuit_budget, forecast_pl |
| `b14_paypal_paypal_python_sdk` | op, payment_rail_plan, ledger_post_plan, invoice_plan, reconciliation | PayPal Python SDK [payments/562, no_license_file] — native ops: payment_rail_pla |
| `b3_ourresearch_unpaywall` | op, doi_normalize, citation_parse, rank | Unpaywall (research_meta) [B3/577] — research: doi_normalize, citation_parse, ra |
| `b3_tradeshift` | op, invoice_plan, reconciliation, ledger_balance | Tradeshift (expense) [B3/646] — expense: invoice_plan, reconciliation, ledger_ba |
| `backtrader` | op, text, query, namespace, k | Backtrader (GPL-3.0) bridge #157: optional package/adapter + OKTIMAS memory. op: |
| `bigcommerce_get_order` | order_id | BigCommerce Orders.get(id). |
| `bigcommerce_list_orders` | limit, page | BigCommerce Orders.all(limit, page). |
| `btcpayserver_btcpayserver_vault` | op, text, query, namespace, k | btcpayserver/btcpayserver-vault (unverified) bridge #2769: optional package/adap |
| `chargebee_cancel_subscription` | subscription_id, params | Chargebee Subscription.cancel (needs CHARGEBEE_ALLOW_WRITE=1). |
| `chargebee_create_subscription` | params | Chargebee Subscription.create (needs CHARGEBEE_ALLOW_WRITE=1). |
| `chargebee_get_customer` | customer_id | Chargebee Customer.retrieve(id). |
| `chargebee_get_invoice` | invoice_id | Chargebee Invoice.retrieve(id). |
| `chargebee_get_subscription` | subscription_id | Chargebee Subscription.retrieve(id). |
| `chargebee_list_customers` | params | Chargebee Customer.list (params optional). |
| `chargebee_list_invoices` | params | Chargebee Invoice.list (params optional). |
| `chargebee_list_subscriptions` | params | Chargebee Subscription.list (params optional). |
| `coupa_list_invoices` | limit | Coupa invoices list. |
| `dhis2_payload` | data_set, period, org_unit, values | Build a DHIS2 dataValueSet payload offline (repo #371, BSD-3). |
| `empire_actions_checkout` | op, stages, triggers, runner, targets | checkout (MIT) [6834/11425] — cicd-pipeline ops: demo | pipeline_plan | runner_m |
| `empire_btcpayserver_btcpayserver` | op, entries, currency, payments, window_hours | btcpayserver (MIT) [3512/11425] — payments-ledger ops: demo | ledger_post_plan | |
| `empire_chargebee_chargebee_python` | op, task, max_steps, tools, thought | chargebee python (MIT) [3851/11425] — general ops: demo | plan | score | compres |
| `empire_clipy_recorder_clipy` | op, goal, target, platform, notes | Clipy (Apache-2.0) [2977/11425] — video ops: demo | action_plan | transcode_plan |
| `empire_crater_invoice_crater` | op, invoice, entries, currency, usage | Crater (AGPL-3.0) [1077/11425] — accounting ops: demo | invoice_plan | ledger_ba |
| `empire_crater_invoice_inc_crater` | op, goal, target, platform, notes | crater (AGPL-3.0) [5489/11425] — fintech ops: demo | ledger_plan | payment_check |
| `empire_derekallard_bambooinvoice` | op, goal, target, platform, notes | BambooInvoice (unverified) [5523/11425] — fintech ops: demo | ledger_plan | paym |
| `empire_ethanplusai_sellbird` | op, name, role, tools, model | sellbird (AGPL-3.0) [10145/11425] — agent-sdk ops: demo | agent_spec | tool_sche |
| `empire_freqtrade_freqtrade` | op, goal, target, platform, notes | freqtrade (GPL-3.0) [8124/11425] — trading-infra ops: demo | fix_plan | fix_chec |
| `empire_freqtrade_freqtrade_strategies` | op, query, platform, format, language | freqtrade-strategies (GPL-3.0) [8653/11425] — erp-suite ops: demo | module_map | |
| `empire_gbeced_pyalgotrade` | op, goal, target, platform, notes | pyalgotrade (Apache-2.0) [5499/11425] — fintech ops: demo | ledger_plan | paymen |
| `empire_hkuds_ai_trader` | op, task, max_steps, tools, thought | AI Trader (unverified) [9964/11425] — agent-architecture ops: demo | plan | scor |
| `empire_invoice_x_invoice2data` | op, fields, standard, value, kind | invoice2data (MIT) [8318/11425] — e-invoicing-tax ops: demo | invoice_format | i |
| `empire_invoiceninja_flutter_package` | op, goal, target, platform, notes | flutter-package (MIT) [8650/11425] — fintech ops: demo | ledger_plan | payment_c |

### destructive — 328 tool(s)

| tool | params | desc |
|---|---|---|
| `academic_research_skills` | op, text, query, namespace, k | academic-research-skills (unverified) bridge #4232: optional package/adapter + O |
| `academic_research_skills_codex` | op, text, query, namespace, k | academic-research-skills-codex (unverified) bridge #4533: optional package/adapt |
| `addyosmani_agent_skills` | op, text, query, namespace, k | agent-skills (unverified) bridge #4196: optional package/adapter + OKTIMAS memor |
| `agent_skills` | op, text, query, namespace, k | agent-skills (unverified) bridge #4051: optional package/adapter + OKTIMAS memor |
| `agent_skills_eval_i` | op, text, query, namespace, k | agent-skills-eval (MIT) bridge #62: optional package/adapter + OKTIMAS memory. o |
| `agent_skills_for_context_engineering` | op, text, query, namespace, k | Agent-Skills-for-Context-Engineering (unverified) bridge #4473: optional package |
| `agentic_awesome_skills` | op, text, query, namespace, k | agentic-awesome-skills (unverified) bridge #3710: optional package/adapter + OKT |
| `agentskills` | op, text, query, namespace, k | agentskills (unverified) bridge #4361: optional package/adapter + OKTIMAS memory |
| `ai_cfo_skill` | op, text, query, namespace, k | ai-cfo-skill (unverified) bridge #3176: optional package/adapter + OKTIMAS memor |
| `ai_research_skills` | op, text, query, namespace, k | AI-Research-SKILLs (unverified) bridge #4552: optional package/adapter + OKTIMAS |
| `anthropic_cybersecurity_skills` | op, text, query, namespace, k | Anthropic-Cybersecurity-Skills (unverified) bridge #3743: optional package/adapt |
| `anthropic_skills` | op, namespace, text, query, k | Anthropic Skills (MIT) - load and use SKILL.md skill packs. Operations: use_skil |
| `anthropic_skills_memory_add` | text, namespace | Anthropic Skills memory add (OKTIMAS memory layer). |
| `anthropic_skills_memory_search` | query, namespace, k | Anthropic Skills memory search (OKTIMAS memory layer). |
| `auto_empirical_research_skills` | op, text, query, namespace, k | Auto-Empirical-Research-Skills (unverified) bridge #4130: optional package/adapt |
| `awesome_agent_skills` | op, text, query, namespace, k | awesome-agent-skills (unverified) bridge #4147: optional package/adapter + OKTIM |
| `awesome_claude_skills` | op, text, query, namespace, k | Awesome Claude Skills (unverified) bridge #B110: optional package/adapter + OKTI |
| `awesome_codex_skills` | op, text, query, namespace, k | awesome-codex-skills (unverified) bridge #4491: optional package/adapter + OKTIM |
| `awesome_gamedev_agent_skills` | op, text, query, namespace, k | awesome-gamedev-agent-skills (unverified) bridge #3892: optional package/adapter |
| `b14_open_aq_openaq_data_format` | op, spc_chart, detect_threshold, footprint_plan, report | OpenAQ Data Format [environment/562, no_license_file] — native ops: spc_chart, d |
| `b14_urbandroid_team_dont_kill_my_app` | op, chart_accessibility, theme_contrast_check, tts_plan, asr_plan | Dont Kill My App [accessibility/562, CC-BY-4.0] — native ops: chart_accessibilit |
| `b2_aiwithabidi_ai_cfo_skill` | op, risk_metrics, fx_convert, ledger_balance, tax_calc | ai-cfo-skill (Finance) [B2/71] — finance: risk_metrics, fx_convert, ledger_balan |
| `b2_evolsb_claude_legal_skill` | op, constraints, prose_lint, report | claude-legal-skill (Legal) [B2/79] — legal: constraints, prose_lint, report. |
| `b4_lottiefiles_motion_design_skill` | op, team_select, debate, moa_layers, episode_stats | motion-design-skill (agents) [B4/315] — agents: team_select, debate, moa_layers, |
| `blender_skills` | op, text, query, namespace, k | blender-skills (unverified) bridge #4084: optional package/adapter + OKTIMAS mem |
| `book_to_skill` | op, text, query, namespace, k | book-to-skill (unverified) bridge #3732: optional package/adapter + OKTIMAS memo |
| `browserskill` | op, text, query, namespace, k | BrowserSkill (MIT) bridge #30: optional package/adapter + OKTIMAS memory. op: in |
| `cangjie_skill` | op, text, query, namespace, k | cangjie-skill (unverified) bridge #4596: optional package/adapter + OKTIMAS memo |
| `chinese_novelist_skill` | op, text, query, namespace, k | chinese-novelist-skill (unverified) bridge #4102: optional package/adapter + OKT |
| `claude_legal_skill` | op, text, query, namespace, k | claude-legal-skill (unverified) bridge #3184: optional package/adapter + OKTIMAS |
| `claude_skills` | op, text, query, namespace, k | claude-skills (unverified) bridge #3772: optional package/adapter + OKTIMAS memo |
| `dashi_ppt_skill` | op, text, query, namespace, k | dashi-ppt-skill (unverified) bridge #3928: optional package/adapter + OKTIMAS me |
| `davekilleen_dex` | op, text, query, namespace, k | Dex (MIT) bridge #4697: optional package/adapter + OKTIMAS memory. op: info | ad |
| `dsh_purge` | op, text, query, namespace, k | dsh-purge (unverified) bridge #4512: optional package/adapter + OKTIMAS memory.  |
| `empire_aaron_he_zhu_aaron_marketing_skills` | op, goal, target, platform, notes | aaron-marketing-skills (Apache-2.0) [10592/11425] — agent-skills ops: demo | ski |
| `empire_addyosmani_agent_skills` | op, task, max_steps, tools, thought | Agent Skills (MIT) [9789/11425] — agent-society ops: demo | plan | score | vote  |
| `empire_addyosmani_web_quality_skills` | op, goal, target, platform, notes | web-quality-skills (MIT) [10576/11425] — agent-skills ops: demo | skill_plan | s |
| `empire_agentchengfeng_chengfeng_videocut_skills` | op, goal, target, platform, notes | chengfeng-videocut-skills (Apache-2.0) [10572/11425] — agent-skills ops: demo |  |
| `empire_agents365_ai_drawio_skill` | op, name, role, tools, model | drawio-skill (MIT) [10154/11425] — agent-sdk ops: demo | agent_spec | tool_schem |
| `empire_agentskills_agentskills` | op, prompt, examples, keywords, task | Agentskills (Apache-2.0) [9931/11425] — prompt-optimization ops: demo | prompt_s |

### send — gated examples (34 total)
`postgresql`, `wa_send`, `repo131_mailpit_request`, `repo131_mailpit_send_test_message`, `repo133_postal_request`, `repo140_yagmail_send`, `repo140_yagmail_info`, `apostrophe_api_call`, `mailu_api_call`, `repo690_32_universal_g_code_sender`, `repo690_139_easypost_python`, `repo690_415_postscriptbarcode`

### exec — gated examples (5 total)
`empire_dicklesworthstone_destructive_command_guard`, `repo690_415_postscriptbarcode`, `lemonsqueezy_update_subscription`, `lemonsqueezy_cancel_subscription`, `shuffle_run_workflow`

### write — gated examples (20 total)
`repo690_2_cq_editor`, `repo690_377_xlsxwriter`, `saltedge_create_connect_session`, `taxjar_create_order`, `taxjar_create_refund`, `chargebee_create_customer`, `lemonsqueezy_update_subscription`, `woocommerce_update_product`, `woocommerce_update_order`, `bigcommerce_update_order`, `magento_create_product`, `prestashop_create_resource`

## How to read this

- A tool may enforce safety internally (super_guard / its own gate); a missing
  param does not prove it is unsafe. This list is a **review queue**, highest
  risk first.
- `brain/super_guard.py` currently defaults to **monitor** (log-only) mode;
  enforce mode is opt-in via `OKTIMAS_SUPER_GUARD_MODE=enforce`.
- Recommended next step: for every `money`/`destructive` ungated hit, confirm
  the internal gate exists; if not, add the approval param before autonomy.
