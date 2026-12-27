# -*- coding: utf-8 -*-
"""Register CAD690 batch-5 adapters in the master queue JSON (2026-12-08)."""
import json
import datetime

QPATH = r'C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json'

ADAPTERS = {
    'wesleybowman/utide': ('brain/repo690_108_utide.py', 'MIT',
                           'https://github.com/wesleybowman/UTide', 108),
    'coolprop/coolprop': ('brain/repo690_177_coolprop.py', 'MIT',
                          'https://github.com/CoolProp/CoolProp', 177),
}

with open(QPATH, encoding='utf-8') as f:
    q = json.load(f)
next_id = max(e.get('queue_id', 0) for e in q) + 1
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

updated = added = 0
seen = set()
for e in q:
    repo = (e.get('repo') or '').lower()
    if repo not in ADAPTERS or repo in seen:
        continue
    seen.add(repo)
    path, lic, url, num = ADAPTERS[repo]
    if e.get('status') in ('PENDING', 'REGISTERED', 'LICENSE_VERIFIED_CLONED'):
        e['status'] = 'LICENSE_VERIFIED_ADAPTER_ADDED'
        e['license'] = lic
        e['license_verified_this_pass'] = True
        e['native_registered_verified'] = True
        e['tests_verified_this_pass'] = True
        e['docs_verified_this_pass'] = True
        e['closed_ts'] = now
        e['note'] = (e.get('note') or '') + \
            (' | adapter %s + tests (2026-12-08, batch5 9/9 pass; pip --target _pylibs)' % path)
        updated += 1

for repo, (path, lic, url, num) in ADAPTERS.items():
    if repo in seen:
        continue
    q.append({
        'queue_id': next_id, 'name': repo.split('/')[-1], 'repo': repo,
        'url': url, 'key': repo,
        'sources': [{'source': 'docs/repo_queue_parts/batch_cad690_list_2026-12-07',
                     'order': num, 'original_number': str(num),
                     'note': 'CAD690 batch 5; pip --target _pylibs (D: disk-blocked), adapter 2026-12-08'}],
        'status': 'LICENSE_VERIFIED_ADAPTER_ADDED',
        'license': lic,
        'license_verified_this_pass': True,
        'upstream_code_vendored': False,
        'native_registered_verified': True,
        'tests_verified_this_pass': True,
        'docs_verified_this_pass': True,
        'sequential': True, 'closed_ts': now,
        'note': 'adapter %s + tests/test_repo690_cad_batch5.py (2026-12-08, 9/9 pass)' % path,
    })
    next_id += 1
    added += 1

with open(QPATH, 'w', encoding='utf-8') as f:
    json.dump(q, f, indent=1, ensure_ascii=False)
print('updated:', updated, 'added:', added, 'total:', len(q))
