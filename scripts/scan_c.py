import os, shutil, sys, time

def is_link(p):
    try:
        if os.path.islink(p):
            return True
        if hasattr(os.path, 'isjunction') and os.path.isjunction(p):
            return True
    except OSError:
        pass
    return False

def walk_size(root):
    total = 0
    n = 0
    for base, dirs, files in os.walk(root, onerror=lambda e: None):
        dirs[:] = [d for d in dirs if not is_link(os.path.join(base, d))]
        for f in files:
            p = os.path.join(base, f)
            try:
                if not is_link(p):
                    total += os.path.getsize(p)
                    n += 1
            except OSError:
                pass
    return total, n

def scan(root, depth=1, limit=20):
    items = []
    for name in os.listdir(root):
        p = os.path.join(root, name)
        if is_link(p):
            continue
        if os.path.isdir(p):
            s, n = walk_size(p)
            items.append((s, n, name))
        else:
            try:
                items.append((os.path.getsize(p), 1, name))
            except OSError:
                pass
    items.sort(reverse=True)
    for s, n, name in items[:limit]:
        print(f'{s/1048576:10.1f} MB {n:9d} files  {name}', flush=True)

target = sys.argv[1] if len(sys.argv) > 1 else 'C:/'
print('=== scanning', target, flush=True)
t0 = time.time()
scan(target)
print('done in', round(time.time() - t0, 1), 's', flush=True)
print('C free MB:', shutil.disk_usage('C:/').free // 1048576, flush=True)
