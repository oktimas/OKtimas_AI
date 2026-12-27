import os
p = "D:/OKTIMAS_REPOS_650D_SRC/margelo__nitro/tests/standalone/nitro-test/nitrogen/generated/apple/swift/Callback___NitroTest__SwiftContainer_swift__Array_swift__Array_swift__Optional___NitroTest__Person______NitroTest__SwiftContainer_swift__Array_swift__Array_swift__Optional___NitroTest__Person___.swift"
print("exists normal:", os.path.exists(p))
pp = "\\\\?\\" + p.replace("/", "\\")
print("exists prefixed:", os.path.exists(pp))
print("size:", os.path.getsize(pp) if os.path.exists(pp) else "NA")
# walk with prefix
root = "\\\\?\\D:\\OKTIMAS_REPOS_650D_SRC\\margelo__nitro\\tests\\standalone\\nitro-test\\nitrogen\\generated\\apple\\swift"
cnt = 0
for r,ds,fs in os.walk(root):
    for f in fs:
        cnt += 1
print("walk count (prefixed) sample:", cnt)