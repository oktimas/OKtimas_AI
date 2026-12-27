try:
    import boxsdk
    print('boxsdk OK', [x for x in dir(boxsdk) if x in ('Client', 'OAuth2', 'DeveloperTokenAuth', 'CCGAuth')])
except Exception as e:
    print('boxsdk import err:', type(e).__name__, str(e)[:200])
import dropbox, inspect
print('dropbox OK; init:', str(inspect.signature(dropbox.Dropbox.__init__))[:200])
print('dropbox files methods:', [m for m in dir(dropbox.Dropbox) if m.startswith('files_')][:20])
