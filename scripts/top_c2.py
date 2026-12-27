import os, shutil, sys

target = sys.argv[1] if len(sys.argv) > 1 else 'C:/'
print('=== ', target)
items = []
try:
    names = os.listdir(target)
except Exception as e:
    print('ERR', e)
    sys.exit()
for name in names:
    p = os.path.join(target, name)
    if not os.path.isdir(p):
        continue
    total = 0
    for root, dirs, files in os.walk(p, onerror=lambda e: None):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    items.append((total, name))
items.sort(reverse=True)
for s, n in items[:15]:
    print(f'{s/1048576:9.1f} MB  {n}')
print('C free MB:', shutil.disk_usage('C:/').free // 1048576, ' D free MB:', shutil.disk_usage('D:/').free // 1048576)
