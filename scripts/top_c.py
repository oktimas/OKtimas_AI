import os, shutil

def dsize(p):
    total = 0
    for root, dirs, files in os.walk(p):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total

roots = ['C:/OKTIMAS_REPOS_650M_SRC', 'C:/OKTIMAS_REPOS_650GK_SRC']
for r in roots:
    print(r, 'exists' if os.path.exists(r) else 'gone')

print('--- C: top level dirs by size ---')
base = 'C:/'
items = []
for name in os.listdir(base):
    p = os.path.join(base, name)
    if not os.path.isdir(p):
        continue
    if name in ('Windows', 'Program Files', 'Program Files (x86)', 'Users', '$Recycle.Bin', 'System Volume Information', 'ProgramData'):
        continue
    try:
        items.append((dsize(p), name))
    except Exception:
        pass
items.sort(reverse=True)
for s, n in items[:20]:
    print(f'{s/1048576:8.1f} MB  {n}')
print('C free MB:', shutil.disk_usage('C:/').free // 1048576)
