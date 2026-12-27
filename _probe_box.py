import inspect
from box_sdk_gen import BoxClient, BoxDeveloperTokenAuth

print('BoxClient init:', str(inspect.signature(BoxClient.__init__))[:250])
print('Auth init:', str(inspect.signature(BoxDeveloperTokenAuth.__init__))[:200])
c = BoxClient(BoxDeveloperTokenAuth(token='fake'))
print('client attrs:', [a for a in dir(c) if not a.startswith('_')][:25])
print('files:', [m for m in dir(c.files) if not m.startswith('_')][:15])
print('folders:', [m for m in dir(c.folders) if not m.startswith('_')][:15])
print('users:', [m for m in dir(c.users) if not m.startswith('_')][:10])
