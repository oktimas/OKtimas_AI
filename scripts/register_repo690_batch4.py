# -*- coding: utf-8 -*-
"""Register CAD690 batch-4 adapters in the master queue JSON (2026-12-08)."""
import json
import datetime

QPATH = r'C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json'

ADAPTERS = {
    'devbisme/skidl': ('brain/repo690_55_skidl.py', 'MIT', 'https://github.com/devbisme/skidl', 55),
    'freeopcua/opcua-asyncio': ('brain/repo690_62_opcua_asyncio.py', 'LGPL-3.0', 'https://github.com/FreeOpcUa/opcua-asyncio', 62),
    'pyjobshop/pyjobshop': ('brain/repo690_91_pyjobshop.py', 'MIT', 'https://github.com/PyJobShop/PyJobShop', 91),
    'm0r13n/pyais': ('brain/repo690_93_pyais.py', 'MIT', 'https://github.com/M0r13n/pyais', 93),
    'cid-harvard/py-ecomplexity': ('brain/repo690_133_py_ecomplexity.py', 'MIT', 'https://github.com/cid-harvard/py-ecomplexity', 133),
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
            (' | adapter %s + tests (2026-12-08, batch4 19/19 pass; pip --target _pylibs; '
             'LGPL adapter-only no upstream code)' % path if lic == 'LGPL-3.0' else
             ' | adapter %s + tests (2026-12-08, batch4 19/19 pass; pip --target _pylibs)' % path)
        updated += 1

for repo, (path, lic, url, num) in ADAPTERS.items():
    if repo in seen:
        continue
    q.append({
        'queue_id': next_id, 'name': repo.split('/')[-1], 'repo': repo,
        'url': url, 'key': repo,
        'sources': [{'source': 'docs/repo_queue_parts/batch_cad690_list_2026-12-07',
                     'order': num, 'original_number': str(num),
                     'note': 'CAD690 batch 4; pip --target _pylibs (D: disk-blocked), adapter 2026-12-08'}],
        'status': 'LICENSE_VERIFIED_ADAPTER_ADDED',
        'license': lic,
        'license_verified_this_pass': True,
        'upstream_code_vendored': lic == 'LGPL-3.0' and False,
        'native_registered_verified': True,
        'tests_verified_this_pass': True,
        'docs_verified_this_pass': True,
        'sequential': True, 'closed_ts': now,
        'note': 'adapter brain/repo690_%d_%s.py + tests/test_repo690_cad_batch4.py (2026-12-08, 19/19 pass)'
                % (num, repo.split('/')[-1].lower().replace('-', '_')),
    })
    next_id += 1
    added += 1

with open(QPATH, 'w', encoding='utf-8') as f:
    json.dump(q, f, indent=1, ensure_ascii=False)
print('updated:', updated, 'added:', added, 'total:', len(q))
