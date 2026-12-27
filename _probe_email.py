import inspect
try:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail
    print('sendgrid OK; Mail sig:', str(inspect.signature(Mail.__init__))[:160])
except Exception as e:
    print('sendgrid err', e)
try:
    import mailgun
    print('mailgun OK:', [x for x in dir(mailgun) if not x.startswith('_')][:12])
except Exception as e:
    print('mailgun err', e)
try:
    import resend
    print('resend OK:', [x for x in dir(resend) if not x.startswith('_')][:12])
    print('resend.Emails.send:', str(inspect.signature(resend.Emails.send))[:100])
except Exception as e:
    print('resend err', e)
try:
    import mailchimp_marketing
    print('mailchimp OK:', [x for x in dir(mailchimp_marketing) if not x.startswith('_')][:10])
    c = mailchimp_marketing.Client()
    print('mailchimp client attrs:', [x for x in dir(c) if not x.startswith('_')][:10])
except Exception as e:
    print('mailchimp err', e)
try:
    import klaviyo
    print('klaviyo OK:', [x for x in dir(klaviyo) if not x.startswith('_')][:12])
except Exception as e:
    print('klaviyo err', e)
try:
    import vonage
    print('vonage OK:', [x for x in dir(vonage) if x in ('Client', 'Sms')])
    print('vonage.Client:', str(inspect.signature(vonage.Client.__init__))[:150])
except Exception as e:
    print('vonage err', e)
try:
    import plivo
    print('plivo OK:', [x for x in dir(plivo) if x in ('RestClient', 'Client')])
    print('plivo RestClient:', str(inspect.signature(plivo.RestClient.__init__))[:120])
except Exception as e:
    print('plivo err', e)
try:
    import gotify
    print('gotify OK:', [x for x in dir(gotify) if not x.startswith('_')][:10])
except Exception as e:
    print('gotify err', e)
try:
    from twilio.rest import Client as TwClient
    print('twilio Client:', str(inspect.signature(TwClient.__init__))[:120])
except Exception as e:
    print('twilio err', e)
try:
    import firebase_admin
    from firebase_admin import messaging
    print('firebase_admin OK; messaging:', [x for x in dir(messaging) if x in ('send', 'Notification', 'Message')])
except Exception as e:
    print('firebase err', e)
