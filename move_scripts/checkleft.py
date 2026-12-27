import os
for name in ['hacs__integration','margelo__nitro']:
    p = 'D:/OKTIMAS_REPOS_650D_SRC/' + name
    pp = '\\\\?\\' + p.replace('/', '\\')
    print(name, 'normal exists', os.path.exists(p), 'prefixed exists', os.path.exists(pp))
    for label, path in [('normal', p), ('prefixed', pp)]:
        try:
            print('  ', label, 'listdir:', os.listdir(path)[:5])
        except Exception as e:
            print('  ', label, 'listdir err:', e)