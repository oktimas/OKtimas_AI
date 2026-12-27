import os, threading

def check(d, result, idx):
    try:
        entries = os.listdir(d + '\\')
        result[idx] = ('OK', len(entries))
    except Exception as e:
        result[idx] = ('ERR', str(e)[:60])

drives = ['G','O','Q','R','S','T','U','V','W','X','Y','Z']
result = [None]*len(drives)
threads = []
for i,d in enumerate(drives):
    t = threading.Thread(target=check, args=(d+':', result, i), daemon=True)
    threads.append(t)
    t.start()

for t in threads:
    t.join(timeout=15)

for i,d in enumerate(drives):
    print(d, result[i])
