import os
for p in [r'C:\OKTIMAS_REPOS_650M_SRC', r'C:\OKTIMAS_REPOS_650GK_SRC', r'C:\OKTIMAS_REPOS_650M', r'C:\OKTIMAS_REPOS_650D_META']:
    if os.path.exists(p):
        total=0; n=0
        for root,_,files in os.walk(p):
            for f in files:
                try:
                    total+=os.path.getsize(os.path.join(root,f)); n+=1
                except: pass
        print(p, 'files=', n, 'MB=', round(total/1e6,1))
    else:
        print(p, 'MISSING')
