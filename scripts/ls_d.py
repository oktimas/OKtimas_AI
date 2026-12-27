import os
d = r'D:\\'
items = sorted(os.listdir(d))
for x in items:
    p = os.path.join(d, x)
    if os.path.isdir(p):
        n = 0
        for root,_,files in os.walk(p):
            n += len(files)
        print(x, 'files=', n)
    else:
        print(x, 'FILE', os.path.getsize(p))
