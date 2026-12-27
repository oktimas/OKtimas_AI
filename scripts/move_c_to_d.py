import os, shutil, time
pairs = [
    (r'C:\OKTIMAS_REPOS_650M_SRC', r'D:\OKTIMAS_REPOS_650M_SRC_FROMC'),
    (r'C:\OKTIMAS_REPOS_650GK_SRC', r'D:\OKTIMAS_REPOS_650GK_SRC_FROMC'),
    (r'C:\OKTIMAS_REPOS_650M', r'D:\OKTIMAS_REPOS_650M_FROMC'),
    (r'C:\OKTIMAS_REPOS_650D_META', r'D:\OKTIMAS_REPOS_650D_META_FROMC'),
]
for src, dst in pairs:
    if not os.path.exists(src):
        print('SKIP missing', src); continue
    if os.path.exists(dst):
        print('SKIP exists', dst); continue
    t0=time.time()
    print('MOVING', src, '->', dst, flush=True)
    shutil.move(src, dst)
    print('DONE', src, 'in', round(time.time()-t0,1), 's', flush=True)
print('ALL DONE')
