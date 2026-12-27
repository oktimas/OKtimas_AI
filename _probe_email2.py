import inspect
import mailgun
print('mailgun.Client:', str(inspect.signature(mailgun.Client.__init__))[:200])
c = mailgun.Client(api_key='key', domain='mg.example.com')
print('mailgun methods:', [m for m in dir(c) if not m.startswith('_')][:20])
try:
    print('mailgun.messages:', [m for m in dir(c.messages) if not m.startswith('_')][:10])
except Exception as e:
    print('mailgun.messages err', e)

import vonage
print('vonage attrs:', [a for a in dir(vonage) if not a.startswith('_')][:20])
try:
    import vonage_sms
    print('vonage_sms:', [a for a in dir(vonage_sms) if not a.startswith('_')][:10])
except Exception as e:
    print('vonage_sms err', e)
try:
    print('vonage.Vonage:', str(inspect.signature(vonage.Vonage.__init__))[:180])
    print('vonage.Auth:', str(inspect.signature(vonage.Auth.__init__))[:180])
except Exception as e:
    print('vonage auth err', e)

import mailchimp_marketing as mc
print('mailchimp set_config:', str(inspect.signature(mc.Client.set_config))[:160])
cc = mc.Client()
print('mailchimp lists:', [m for m in dir(cc.lists) if not m.startswith('_')][:10])
print('mailchimp campaigns:', [m for m in dir(cc.campaigns) if not m.startswith('_')][:10])

from klaviyo import Klaviyo
print('klaviyo Klaviyo:', str(inspect.signature(Klaviyo.__init__))[:160])
k = Klaviyo(api_key='pk_fake')
print('klaviyo methods:', [m for m in dir(k) if not m.startswith('_')][:20])

import gotify
print('gotify.Gotify:', str(inspect.signature(gotify.Gotify.__init__))[:200])
print('gotify G methods:', [m for m in dir(gotify.Gotify) if not m.startswith('_')][:15])

import resend
print('resend attr api_key exists:', hasattr(resend, 'api_key'))
