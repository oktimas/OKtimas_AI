from klaviyo import Klaviyo
k = Klaviyo(private_token='pk_fake')
print('klaviyo methods:', [x for x in dir(k) if not x.startswith('_')][:25])
import mailgun
try:
    c = mailgun.Client(api_key='key', domain='mg.example.com')
    print('mailgun kwargs OK')
except Exception as e:
    print('mailgun kwargs err:', type(e).__name__, str(e)[:150])
import resend
print('resend Emails:', [x for x in dir(resend.Emails) if not x.startswith('_')][:6])
