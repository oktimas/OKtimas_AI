import os, stat
def force_delete(root):
    pref = '\\\\?\\' + root.replace('/', '\\')
    # walk top-down, collect
    for dirpath, dirnames, filenames in os.walk(pref, topdown=False):
        for fn in filenames:
            fp = os.path.join(dirpath, fn)
            try:
                os.chmod(fp, stat.S_IWRITE | stat.S_IREAD)
                os.remove(fp)
            except OSError as e:
                print('file del err', fp, e)
        # remove empty dir
        try:
            os.chmod(dirpath, stat.S_IWRITE | stat.S_IREAD)
            os.rmdir(dirpath)
        except OSError as e:
            print('dir del err', dirpath, e)
    # remove top
    try:
        os.chmod(pref, stat.S_IWRITE | stat.S_IREAD)
        os.rmdir(pref)
        print('top removed')
    except OSError as e:
        print('top del err', e)

for name in ['hacs__integration','margelo__nitro']:
    force_delete('D:/OKTIMAS_REPOS_650D_SRC/' + name)
# remove src dir if empty
try:
    os.rmdir('D:/OKTIMAS_REPOS_650D_SRC')
    print('src removed')
except OSError as e:
    print('src rmdir:', e)
    print('remaining:', os.listdir('D:/OKTIMAS_REPOS_650D_SRC'))