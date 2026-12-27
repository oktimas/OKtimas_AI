import json, re
data = json.load(open(r'C:\Users\Ibm\AppData\Local\CloudStoreX\mounts.state.json'))
for m in data:
    rj = json.loads(m['RequestJson'])
    d = rj['Definition']
    print(m['Letter'], '->', d['DriveLetter'], d['RemoteName'], d['DisplayName'])
