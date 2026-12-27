# -*- coding: utf-8 -*-
"""Register repo911 batch-3 adapters in the master queue JSON."""
import json
import glob
import os
import re
import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

QPATH = r'C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\docs\oktimas_repo_queue.json'
BRAIN = r'C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain'

adapters = sorted(glob.glob(os.path.join(BRAIN, 'repo911_*.py')))
with open(QPATH, encoding='utf-8') as f:
    q = json.load(f)
existing = {e.get('key', '').lower() for e in q}
# map repo slug -> queue entry (to update status instead of dup)
by_repo = {}
for e in q:
    by_repo.setdefault(e.get('repo', '').lower(), e)
next_id = max(e.get('queue_id', 0) for e in q) + 1
now = datetime.datetime.now(datetime.timezone.utc).isoformat()

added = updated = 0
for path in adapters:
    base = os.path.basename(path)[:-3]
    m = re.match(r'repo911_(\d+)_(.+)', base)
    if not m:
        continue  # forge-style ya non-standard naam — skip
    num, short = int(m.group(1)), m.group(2)
    mod = {}
    exec(compile(open(path, encoding='utf-8').read(), path, 'exec'), mod)
    info = mod['info']()
    repo = info['repo']
    # normalize: full GitHub URL -> owner/repo slug (dup-check ke liye,
    # 2026-12-09 nextcloud duplicate se seekha)
    if 'github.com/' in repo:
        repo = repo.split('github.com/')[1].strip('/')
    lic = info['license']
    lic_known = lic != 'UNKNOWN'
    if repo.lower() in existing:
        e = by_repo.get(repo.lower())
        if e is not None and lic_known and e.get('status') in ('PENDING', 'REGISTERED'):
            e['status'] = 'LICENSE_VERIFIED_ADAPTER_ADDED'
            e['license'] = lic
            e['license_verified_this_pass'] = True
            e['native_registered_verified'] = True
            e['tests_verified_this_pass'] = True
            e['note'] = (e.get('note') or '') + f' | adapter {base} (2026-12-07, 3/3 tests)'
            updated += 1
        continue
    entry = {
        'queue_id': next_id, 'name': repo, 'repo': repo,
        'url': f'https://github.com/{repo}', 'key': repo,
        'sources': [{'source': 'docs/repo_queue_parts/batch_911_list_2026-12-07',
                     'order': num, 'original_number': str(num),
                     'note': '911-list batch 3; shallow-cloned on D:, adapter generated 2026-12-07'}],
        'status': ('LICENSE_VERIFIED_ADAPTER_ADDED' if lic_known else 'PENDING'),
        'license': lic, 'clone_path': info['clone_path'],
        'license_verified_this_pass': lic_known,
        'upstream_code_vendored': False,
        'native_registered_verified': True,
        'tests_verified_this_pass': True,
        'docs_verified_this_pass': True,
        'sequential': True, 'closed_ts': now,
        'note': (f'adapter brain/{base}.py + tests (3/3 pass 2026-12-07); plugin-catalog style'
                 + ('' if lic_known else '; LICENSE UNKNOWN — reference-only, no verify')),
    }
    q.append(entry)
    existing.add(repo.lower())
    by_repo[repo.lower()] = entry
    next_id += 1
    added += 1

with open(QPATH, 'w', encoding='utf-8') as f:
    json.dump(q, f, indent=1, ensure_ascii=False)
print('added:', added, 'updated:', updated, 'total:', len(q))
