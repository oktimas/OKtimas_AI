# Empire B3 Truth Audit — rows 351–760

**Measured:** 2026-12-23 16:11 +0500 · **Script:** `scripts/audit_b3_truth.py` · **Raw:** `docs/EMPIRE_B3_TRUTH.json`

## 1. Summary

| Metric | Value |
|---|---|
| Rows | 367 |
| Active rows | 142 |
| Duplicate claims | 225 |
| real_binding (all rows) | 274 |
| native_logic (all rows) | 4 |
| shallow_module (all rows) | 12 |
| missing_module (all rows) | 77 |
| Work queue (not real_binding) | 93 |

## 2. Duplicate claims truth

| Claim | Count |
|---|---|
| `empire_550` claims | 223 |
| …with empire tool registered in TOOLS | 18 |
| …with empire module file present | 223 |
| …with real_binding brain module | 154 |

## 3. Per-category classification

| Category | Rows | real_binding | native_logic | shallow_module | missing_module |
|---|---|---|---|---|---|
| appsec | 15 | 10 | 0 | 2 | 3 |
| banking | 10 | 10 | 0 | 0 | 0 |
| crm_support | 8 | 8 | 0 | 0 | 0 |
| defi | 13 | 8 | 0 | 0 | 5 |
| dfir | 10 | 7 | 0 | 0 | 3 |
| dicom | 9 | 9 | 0 | 0 | 0 |
| dstorage | 11 | 9 | 0 | 0 | 2 |
| ecommerce | 7 | 7 | 0 | 0 | 0 |
| email_mkt | 16 | 16 | 0 | 0 | 0 |
| esign | 4 | 4 | 0 | 0 | 0 |
| expense | 13 | 8 | 0 | 0 | 5 |
| gov_proc | 8 | 6 | 0 | 0 | 2 |
| health_fhir | 18 | 18 | 0 | 0 | 0 |
| honeypot | 5 | 0 | 2 | 0 | 3 |
| hr_payroll | 13 | 11 | 0 | 1 | 1 |
| iam | 11 | 11 | 0 | 0 | 0 |
| ldap | 5 | 2 | 2 | 0 | 1 |
| malware | 5 | 5 | 0 | 0 | 0 |
| messaging | 18 | 13 | 0 | 1 | 4 |
| network_sec | 4 | 4 | 0 | 0 | 0 |
| phishing_sim | 3 | 0 | 0 | 0 | 3 |
| project_mgmt | 16 | 16 | 0 | 0 | 0 |
| recon | 11 | 8 | 0 | 0 | 3 |
| red_team | 14 | 1 | 0 | 2 | 11 |
| research_meta | 9 | 6 | 0 | 0 | 3 |
| sanctions | 1 | 1 | 0 | 0 | 0 |
| sbom | 4 | 4 | 0 | 0 | 0 |
| sms_voice | 23 | 23 | 0 | 0 | 0 |
| soc | 10 | 10 | 0 | 0 | 0 |
| social | 7 | 7 | 0 | 0 | 0 |
| storage | 14 | 10 | 0 | 0 | 4 |
| tax_billing | 7 | 7 | 0 | 0 | 0 |
| web3 | 45 | 15 | 0 | 6 | 24 |

## 4. Real bindings (verified by heuristic)

| # | Repo | Module |
|---|---|---|
| 351 | `plaid/plaid-python` | `brain/plaid_integration.py` |
| 352 | `truelayer/truelayer-python` | `brain/truelayer_integration.py` |
| 353 | `openbankinguk/*` | `brain/openbanking_uk_integration.py` |
| 354 | `saltedge/*` | `brain/saltedge_integration.py` |
| 355 | `tinkoff/*` | `brain/tink_integration.py` |
| 356 | `yodlee/*` | `brain/yodlee_integration.py` |
| 357 | `mxenabled/*` | `brain/mx_integration.py` |
| 358 | `finicity/*` | `brain/finicity_integration.py` |
| 359 | `visa/*` | `brain/visa_integration.py` |
| 360 | `mastercard/*` | `brain/mastercard_integration.py` |
| 361 | `avade/avatax-rest-v2-python-sdk` | `brain/avalara_integration.py` |
| 362 | `taxjar/taxjar-python` | `brain/taxjar_integration.py` |
| 363 | `chargebee/chargebee-python` | `brain/chargebee_integration.py` |
| 364 | `recurly/recurly-client-python` | `brain/recurly_integration.py` |
| 365 | `zuora/*` | `brain/zuora_integration.py` |
| 367 | `paddlehq/paddle-python-sdk` | `brain/paddle_integration.py` |
| 368 | `lmsqueezy/*` | `brain/lemonsqueezy_integration.py` |
| 369 | `shopify/shopify_python_api` | `brain/shopify_integration.py` |
| 370 | `woocommerce/woocommerce-python` | `brain/woocommerce_integration.py` |
| 371 | `bigcommerce/bigcommerce-api-python` | `brain/bigcommerce_integration.py` |
| 372 | `magento/*` | `brain/magento_integration.py` |
| 373 | `prestashop/*` | `brain/prestashop_integration.py` |
| 375 | `gs1/epcis` | `brain/gs1_epcis_integration.py` |
| 376 | `gs1/epcis` | `brain/gs1_epcis_integration.py` |
| 377 | `opensanctions/opensanctions` | `brain/opensanctions_integration.py` |
| 382 | `misp/misp` | `brain/soc_platforms_integration.py` |
| 383 | `opencti-platform/opencti` | `brain/soc_platforms_integration.py` |
| 384 | `yeti-platform/yeti` | `brain/soc_platforms_integration.py` |
| 385 | `thehive-project/thehive` | `brain/soc_platforms_integration.py` |
| 386 | `shuffle/shuffle` | `brain/soc_platforms_integration.py` |
| 388 | `velocidex/velociraptor` | `brain/soc_dfir_platforms_integration.py` |
| 389 | `google/grr` | `brain/soc_dfir_platforms_integration.py` |
| 390 | `osquery/osquery` | `brain/sec_cli_integration.py` |
| 391 | `wazuh/wazuh` | `brain/soc_dfir_platforms_integration.py` |
| 392 | `security-onion-solutions/securityonion` | `brain/soc_dfir_platforms_integration.py` |
| 393 | `oisf/suricata` | `brain/sec_cli_integration.py` |
| 394 | `zeek/zeek` | `brain/sec_cli_integration.py` |
| 395 | `snort3/snort3` | `brain/sec_cli_integration.py` |
| 396 | `virustotal/yara` | `brain/sec_cli_integration.py` |
| 397 | `mandiant/capa` | `brain/sec_cli_integration.py` |
| 398 | `nationalsecurityagency/ghidra` | `brain/sec_cli_integration.py` |
| 399 | `radareorg/radare2` | `brain/sec_cli_integration.py` |
| 400 | `cuckoosandbox/cuckoo` | `brain/soc_dfir_platforms_integration.py` |
| 402 | `sleuthkit/sleuthkit` | `brain/sec_cli_integration.py` |
| 403 | `volatilityfoundation/volatility3` | `brain/sec_cli_integration.py` |
| 405 | `log2timeline/plaso` | `brain/sec_cli_integration.py` |
| 406 | `log2timeline/timesketch` | `brain/soc_dfir_platforms_integration.py` |
| 407 | `thehive-project/cortex-analyzers` | `brain/soc_dfir_platforms_integration.py` |
| 408 | `smicallef/spiderfoot` | `brain/soc_dfir_platforms_integration.py` |
| 409 | `laramies/theharvester` | `brain/sec_cli_integration.py` |
| 410 | `owasp-amass/amass` | `brain/sec_cli_integration.py` |
| 412 | `sherlock-project/sherlock` | `brain/sec_cli_integration.py` |
| 413 | `megadose/holehe` | `brain/sec_cli_integration.py` |
| 416 | `elceef/dnstwist` | `brain/sec_cli_integration.py` |
| 417 | `projectdiscovery/subfinder` | `brain/sec_cli_integration.py` |
| 418 | `tomnomnom/assetfinder` | `brain/sec_cli_integration.py` |
| 420 | `projectdiscovery/nuclei` | `brain/sec_cli_integration.py` |
| 421 | `defectdojo/django-defectdojo` | `brain/soc_dfir_platforms_integration.py` |
| 422 | `infobyte/faraday` | `brain/soc_dfir_platforms_integration.py` |
| 423 | `greenbone/*` | `brain/gvm_integration.py` |
| 424 | `gitleaks/gitleaks` | `brain/sec_cli_integration.py` |
| 425 | `trufflesecurity/trufflehog` | `brain/sec_cli_integration.py` |
| 426 | `falcosecurity/falco` | `brain/sec_cli_integration.py` |
| 427 | `aquasecurity/trivy` | `brain/sec_cli_integration.py` |
| 428 | `anchore/grype` | `brain/sec_cli_integration.py` |
| 429 | `anchore/syft` | `brain/sec_cli_integration.py` |
| 430 | `cyclonedx/cyclonedx-python-lib` | `brain/cyclonedx_integration.py` |
| 431 | `spdx/tools-python` | `brain/spdx_integration.py` |
| 432 | `fossology/fossology` | `brain/soc_dfir_platforms_integration.py` |
| 433 | `openscap/openscap` | `brain/sec_cli_integration.py` |
| 434 | `cisofy/lynis` | `brain/sec_cli_integration.py` |
| 435 | `keycloak/keycloak` | `brain/iam_platforms_integration.py` |
| 436 | `casdoor/casdoor` | `brain/iam_platforms_integration.py` |
| 437 | `supertokens/supertokens-core` | `brain/iam_platforms_integration.py` |
| 438 | `ory/kratos` | `brain/iam_platforms_integration.py` |
| 439 | `ory/hydra` | `brain/iam_platforms_integration.py` |
| 440 | `osohq/oso` | `brain/iam_platforms_integration.py` |
| 441 | `permitio/opal` | `brain/iam_platforms_integration.py` |
| 442 | `openfga/openfga` | `brain/iam_platforms_integration.py` |
| 443 | `authzed/spicedb` | `brain/iam_platforms_integration.py` |
| 444 | `simplesamlphp/simplesamlphp` | `brain/saml_integration.py` |
| 445 | `shibboleth/*` | `brain/saml_integration.py` |
| 446 | `389ds/389-ds-base` | `brain/ldap_integration.py` |
| 447 | `openldap/openldap` | `brain/ldap_integration.py` |
| 462 | `sigmahq/sigma` | `brain/sigma_integration.py` |
| 463 | `elastic/detection-rules` | `brain/soc_dfir_platforms_integration.py` |
| 464 | `redcanaryco/atomic-red-team` | `brain/atomic_red_team_integration.py` |
| 475 | `ethereum/web3.py` | `brain/web3_integration.py` |
| 476 | `web3/web3.js` | `brain/web3_integration.py` |
| 485 | `kevinheavey/solana-py` | `brain/web3_integration.py` |
| 488 | `petertodd/python-bitcoinlib` | `brain/web3_integration.py` |
| 489 | `smartcontractkit/chainlink` | `brain/web3_integration.py` |
| 492 | `pyth-network/pyth-crosschain` | `brain/defi_apis_integration.py` |
| 493 | `layerzero-labs/layerzero-v2` | `brain/defi_apis_integration.py` |
| 494 | `axelarnetwork/axelar-core` | `brain/defi_apis_integration.py` |
| 495 | `wormhole-foundation/wormhole` | `brain/defi_apis_integration.py` |
| 497 | `graphprotocol/graph-node` | `brain/defi_apis_integration.py` |
| 498 | `subsquid/subsquid-sdk` | `brain/defi_apis_integration.py` |
| 503 | `safe-global/safe-contracts` | `brain/defi_apis_integration.py` |
| 504 | `safe-global/safe-core-sdk` | `brain/defi_apis_integration.py` |
| 506 | `snapshot-labs/snapshot` | `brain/defi_apis_integration.py` |
| 526 | `projectopensea/opensea-js` | `brain/defi_apis_integration.py` |
| 529 | `uniswap/v3-sdk` | `brain/web3_integration.py` |
| 530 | `0xproject/protocol` | `brain/defi_apis_integration.py` |
| 531 | `1inch/*` | `brain/defi_apis_integration.py` |
| 532 | `aave/aave-v3-core` | `brain/web3_integration.py` |
| 533 | `compound-finance/compound-protocol` | `brain/web3_integration.py` |
| 534 | `dydxprotocol/*` | `brain/defi_apis_integration.py` |
| 535 | `gmx-io/gmx-contracts` | `brain/defi_apis_integration.py` |
| 537 | `yearn/yearn-vaults` | `brain/defi_apis_integration.py` |
| 541 | `openemr/openemr` | `brain/fhir_integration.py` |
| 542 | `openmrs/openmrs-core` | `brain/fhir_integration.py` |
| 543 | `gnuhealth/*` | `brain/health_apis_integration.py` |
| 544 | `hospitalrun/hospitalrun-frontend` | `brain/health_apis_integration.py` |
| 545 | `bahmni/bahmni` | `brain/health_apis_integration.py` |
| 546 | `osehra/vista` | `brain/health_apis_integration.py` |
| 547 | `hapifhir/org.hl7.fhir.r4` | `brain/fhir_integration.py` |
| 548 | `hapifhir/hapi-fhir-jpaserver-starter` | `brain/fhir_integration.py` |
| 549 | `microsoft/fhir-server` | `brain/fhir_integration.py` |
| 550 | `firelyteam/firely-net-sdk` | `brain/health_apis_integration.py` |
| 551 | `nazrulworld/fhir.resources` | `brain/fhir_integration.py` |
| 552 | `cds-hooks/cds-hooks` | `brain/health_apis_integration.py` |
| 553 | `opencds/*` | `brain/health_apis_integration.py` |
| 554 | `pydicom/pydicom` | `brain/pydicom_integration.py` |
| 555 | `pydicom/pynetdicom` | `brain/health_apis_integration.py` |
| 556 | `orthanc-server/orthanc` | `brain/health_apis_integration.py` |
| 557 | `dcm4che/dcm4che` | `brain/health_apis_integration.py` |
| 558 | `malaterre/gdcm` | `brain/health_apis_integration.py` |
| 559 | `dcmtk/dcmtk` | `brain/health_apis_integration.py` |
| 560 | `mitk/mitk` | `brain/health_apis_integration.py` |
| 561 | `insightsoftwareconsortium/itk` | `brain/health_apis_integration.py` |
| 562 | `simpleitk/simpleitk` | `brain/health_apis_integration.py` |
| 565 | `hapifhir/hapi-hl7v2` | `brain/health_apis_integration.py` |
| 566 | `nextgenhealthcare/connect` | `brain/health_apis_integration.py` |
| 567 | `ihtsdo/snowstorm` | `brain/health_apis_integration.py` |
| 570 | `loinc/loinc` | `brain/health_apis_integration.py` |
| 571 | `fda/openfda` | `brain/health_apis_integration.py` |
| 573 | `ourresearch/openalex` | `brain/research_apis_integration.py` |
| 574 | `crossref/rest-api-doc` | `brain/research_apis_integration.py` |
| 575 | `datacite/*` | `brain/research_apis_integration.py` |
| 576 | `orcid/*` | `brain/research_apis_integration.py` |
| 577 | `ourresearch/unpaywall` | `brain/research_apis_integration.py` |
| 578 | `core-api/*` | `brain/research_apis_integration.py` |
| 584 | `redmine/redmine` | `brain/pm_helpdesk_integration.py` |
| 585 | `opf/openproject` | `brain/pm_helpdesk_integration.py` |
| 586 | `taigaio/taiga-back` | `brain/pm_helpdesk_integration.py` |
| 587 | `wekan/wekan` | `brain/pm_helpdesk_integration.py` |
| 588 | `go-vikunja/vikunja` | `brain/dstorage_vendor_integration.py` |
| 589 | `kanboard/kanboard` | `brain/pm_helpdesk_integration.py` |
| 590 | `mattermost/focalboard` | `brain/dstorage_vendor_integration.py` |
| 591 | `osticket/osticket` | `brain/dstorage_vendor_integration.py` |
| 592 | `zammad/zammad` | `brain/pm_helpdesk_integration.py` |
| 594 | `limsurey/limesurvey` | `brain/enterprise_apis_integration.py` |
| 595 | `formbricks/formbricks` | `brain/formbricks_integration.py` |
| 596 | `surveyjs/survey-library` | `brain/enterprise_apis_integration.py` |
| 597 | `kobotoolbox/kobocollect` | `brain/enterprise_apis_integration.py` |
| 598 | `enketo/enketo-express` | `brain/enterprise_apis_integration.py` |
| 599 | `docusign/docusign-python-client` | `brain/esign_integration.py` |
| 600 | `hellosign/dropbox-sign-python` | `brain/esign_integration.py` |
| 601 | `adobe/*` | `brain/esign_integration.py` |
| 602 | `signnow/*` | `brain/esign_integration.py` |
| 605 | `opencorporates/*` | `brain/corp_data_integration.py` |
| 608 | `gleif/*` | `brain/corp_data_integration.py` |
| 609 | `companyhouse/*` | `brain/corp_data_integration.py` |
| 610 | `openownership/*` | `brain/enterprise_apis_integration.py` |
| 612 | `ungm/*` | `brain/enterprise_apis_integration.py` |
| 613 | `worldbank/*` | `brain/corp_data_integration.py` |
| 616 | `ec.europa.eu/esco` | `brain/enterprise_apis_integration.py` |
| 617 | `onetcenter/*` | `brain/enterprise_apis_integration.py` |
| 619 | `affinda/*` | `brain/enterprise_apis_integration.py` |
| 620 | `toggl/toggl_api_docs` | `brain/time_jobs_integration.py` |
| 621 | `clockify/clockify-api` | `brain/time_jobs_integration.py` |
| 622 | `harvestapi/*` | `brain/time_jobs_integration.py` |
| 623 | `greenhouse/*` | `brain/time_jobs_integration.py` |
| 624 | `lever/*` | `brain/time_jobs_integration.py` |
| 626 | `getjobber/*` | `brain/enterprise_apis_integration.py` |
| 627 | `bamboohr/*` | `brain/enterprise_apis_integration.py` |
| 628 | `gusto/*` | `brain/enterprise_apis_integration.py` |
| 629 | `deel/*` | `brain/enterprise_apis_integration.py` |
| 630 | `remote/*` | `brain/enterprise_apis_integration.py` |
| 631 | `rippling/*` | `brain/enterprise_apis_integration.py` |
| 632 | `expensify/app` | `brain/enterprise_apis_integration.py` |
| 633 | `ramp/*` | `brain/enterprise_apis_integration.py` |
| 634 | `brexhq/*` | `brain/enterprise_apis_integration.py` |
| 635 | `pleo-io/*` | `brain/enterprise_apis_integration.py` |
| 636 | `spendesk/*` | `brain/enterprise_apis_integration.py` |
| 640 | `coupa/*` | `brain/enterprise_apis_integration.py` |
| 646 | `tradeshift/*` | `brain/enterprise_apis_integration.py` |
| 647 | `taulia/*` | `brain/enterprise_apis_integration.py` |
| 650 | `docuware/*` | `brain/dstorage_vendor_integration.py` |
| 651 | `m-files/*` | `brain/dstorage_vendor_integration.py` |
| 652 | `pnp/*` | `brain/dstorage_vendor_integration.py` |
| 653 | `googleapis/google-api-python-client` | `brain/storage_integration.py` |
| 654 | `dropbox/dropbox-sdk-python` | `brain/storage_integration.py` |
| 655 | `box/box-python-sdk` | `brain/storage_integration.py` |
| 656 | `egnyte/*` | `brain/storage_integration.py` |
| 657 | `pcloudcom/*` | `brain/storage_integration.py` |
| 659 | `owncloud/core` | `brain/storage_integration.py` |
| 662 | `resilio/*` | `brain/dstorage_vendor_integration.py` |
| 666 | `siafoundation/*` | `brain/dstorage_vendor_integration.py` |
| 667 | `storj/storj` | `brain/dstorage_vendor_integration.py` |
| 668 | `filecoin-project/*` | `brain/dstorage_vendor_integration.py` |
| 669 | `ipfs/kubo` | `brain/storage_integration.py` |
| 670 | `ipfs-shipyard/py-ipfs-http-client` | `brain/storage_integration.py` |
| 672 | `ethersphere/swarm` | `brain/dstorage_vendor_integration.py` |
| 673 | `arweaveteam/arweave` | `brain/storage_integration.py` |
| 675 | `bundlr-network/*` | `brain/dstorage_vendor_integration.py` |
| 676 | `ceramicnetwork/ceramic` | `brain/dstorage_vendor_integration.py` |
| 679 | `lens-protocol/*` | `brain/dstorage_vendor_integration.py` |
| 680 | `farcasterxyz/*` | `brain/dstorage_vendor_integration.py` |
| 681 | `nostr-protocol/nostr` | `brain/dstorage_vendor_integration.py` |
| 682 | `bluesky-social/atproto` | `brain/social_messaging_integration.py` |
| 683 | `halcy/mastodon.py` | `brain/social_messaging_integration.py` |
| 684 | `praw-dev/praw` | `brain/social_messaging_integration.py` |
| 685 | `tweepy/tweepy` | `brain/social_messaging_integration.py` |
| 686 | `python-telegram-bot/python-telegram-bot` | `brain/social_messaging_integration.py` |
| 687 | `aiogram/aiogram` | `brain/social_messaging_integration.py` |
| 688 | `lonamiwebs/telethon` | `brain/social_messaging_integration.py` |
| 689 | `rapptz/discord.py` | `brain/social_messaging_integration.py` |
| 690 | `nextcord/nextcord` | `brain/social_messaging_integration.py` |
| 696 | `slackapi/bolt-python` | `brain/social_messaging_integration.py` |
| 697 | `googleapis/*` | `brain/social_messaging_integration.py` |
| 698 | `microsoft/botbuilder-python` | `brain/social_messaging_integration.py` |
| 699 | `twilio/twilio-python` | `brain/email_sms_integration.py` |
| 700 | `vonage/vonage-python-sdk` | `brain/email_sms_integration.py` |
| 701 | `messagebird/messagebird-python` | `brain/email_sms_integration.py` |
| 702 | `plivo/plivo-python` | `brain/email_sms_integration.py` |
| 703 | `africastalkingltd/*` | `brain/email_sms_integration.py` |
| 705 | `onesignal/*` | `brain/email_sms_integration.py` |
| 706 | `firebase/*` | `brain/email_sms_integration.py` |
| 707 | `gotify/server` | `brain/email_sms_integration.py` |
| 711 | `trycourier/*` | `brain/email_sms_integration.py` |
| 712 | `knocklabs/*` | `brain/email_sms_integration.py` |
| 714 | `resend/resend-python` | `brain/email_sms_integration.py` |
| 715 | `wildbit/*` | `brain/email_sms_integration.py` |
| 716 | `sendgrid/sendgrid-python` | `brain/email_sms_integration.py` |
| 717 | `mailgun/mailgun-python` | `brain/email_sms_integration.py` |
| 718 | `sparkpost/*` | `brain/email_sms_integration.py` |
| 719 | `boto/boto3` | `brain/enterprise_apis_integration.py` |
| 720 | `mailchimp/mailchimp-marketing-python` | `brain/email_sms_integration.py` |
| 721 | `klaviyo/*` | `brain/email_sms_integration.py` |
| 722 | `getbrevo/brevo-python` | `brain/email_sms_integration.py` |
| 723 | `customerio/*` | `brain/enterprise_apis_integration.py` |
| 724 | `iterable/*` | `brain/enterprise_apis_integration.py` |
| 725 | `braze-inc/*` | `brain/enterprise_apis_integration.py` |
| 726 | `urbanairship/*` | `brain/enterprise_apis_integration.py` |
| 727 | `clevertap/*` | `brain/enterprise_apis_integration.py` |
| 728 | `moengage/*` | `brain/enterprise_apis_integration.py` |
| 729 | `webengage/*` | `brain/enterprise_apis_integration.py` |
| 730 | `intercom/*` | `brain/email_sms_integration.py` |
| 731 | `zendesk/*` | `brain/email_sms_integration.py` |
| 732 | `freshworks/*` | `brain/email_sms_integration.py` |
| 733 | `helpscout/*` | `brain/email_sms_integration.py` |
| 734 | `gorgias/*` | `brain/email_sms_integration.py` |
| 735 | `kustomer/*` | `brain/dstorage_vendor_integration.py` |
| 736 | `gladly/*` | `brain/dstorage_vendor_integration.py` |
| 737 | `aircall/*` | `brain/enterprise_apis_integration.py` |
| 738 | `ringcentral/*` | `brain/email_sms_integration.py` |
| 739 | `dialpad/*` | `brain/enterprise_apis_integration.py` |
| 740 | `nextiva/*` | `brain/dstorage_vendor_integration.py` |
| 741 | `8x8/*` | `brain/dstorage_vendor_integration.py` |
| 743 | `sinch/*` | `brain/email_sms_integration.py` |
| 745 | `bandwidth/*` | `brain/email_sms_integration.py` |
| 746 | `team-telnyx/*` | `brain/email_sms_integration.py` |
| 747 | `signalwire/*` | `brain/email_sms_integration.py` |
| 749 | `vicidial/vicidial` | `brain/enterprise_apis_integration.py` |
| 750 | `goautodial/*` | `brain/dstorage_vendor_integration.py` |
| 754 | `opensips/opensips` | `brain/dstorage_vendor_integration.py` |
| 755 | `yatevoip/yate` | `brain/dstorage_vendor_integration.py` |
| 756 | `mypurecloud/*` | `brain/enterprise_apis_integration.py` |
| 757 | `amazon-connect/*` | `brain/enterprise_apis_integration.py` |
| 758 | `five9/*` | `brain/dstorage_vendor_integration.py` |
| 759 | `nice/*` | `brain/dstorage_vendor_integration.py` |
| 760 | `calabrio/*` | `brain/dstorage_vendor_integration.py` |

## 5. Honest limits

- Classification heuristic hai (imports/HTTP/subprocess/substantive funcs);
  is liye `native_logic` aur `real_binding` boundary par manual review zaroori hai.
- `duplicate_of` claims ko sirf registry/module presence se verify kiya gaya —
  scaffold tool hona asli capability ka proof NAHI hai.
- Ye audit network nahi karta; license/link status pehle ki B3 specs se liye gaye hain.
