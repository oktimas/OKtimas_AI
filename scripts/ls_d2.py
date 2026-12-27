import os
d = r'D:\\'
items = sorted(os.listdir(d))
for x in items:
    p = os.path.join(d, x)
    print(x, 'DIR' if os.path.isdir(p) else 'FILE')
