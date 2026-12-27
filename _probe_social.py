import inspect
try:
    from atproto import Client as AtClient
    print('atproto Client OK; methods:', [m for m in dir(AtClient) if m in ('login', 'send_post', 'get_profile', 'com')])
except Exception as e:
    print('atproto err', e)
try:
    from mastodon import Mastodon
    print('Mastodon init:', str(inspect.signature(Mastodon.__init__))[:200])
    print('Mastodon methods:', [m for m in dir(Mastodon) if m in ('timeline_home', 'status_post', 'account_verify_credentials', 'account')][:6])
except Exception as e:
    print('mastodon err', e)
try:
    import praw
    print('praw Reddit init:', str(inspect.signature(praw.Reddit.__init__))[:200])
except Exception as e:
    print('praw err', e)
try:
    import tweepy
    print('tweepy Client init:', str(inspect.signature(tweepy.Client.__init__))[:200])
except Exception as e:
    print('tweepy err', e)
try:
    from telegram import Bot as TgBot
    print('telegram Bot init:', str(inspect.signature(TgBot.__init__))[:120])
except Exception as e:
    print('telegram err', e)
try:
    from aiogram import Bot as AiBot
    print('aiogram Bot init:', str(inspect.signature(AiBot.__init__))[:120])
except Exception as e:
    print('aiogram err', e)
try:
    from telethon import TelegramClient
    print('telethon init:', str(inspect.signature(TelegramClient.__init__))[:150])
except Exception as e:
    print('telethon err', e)
try:
    import nextcord
    print('nextcord Client init:', str(inspect.signature(nextcord.Client.__init__))[:120])
except Exception as e:
    print('nextcord err', e)
try:
    from slack_sdk import WebClient
    print('slack WebClient init:', str(inspect.signature(WebClient.__init__))[:150])
except Exception as e:
    print('slack err', e)
try:
    from slack_bolt import App
    print('slack_bolt App init:', str(inspect.signature(App.__init__))[:150])
except Exception as e:
    print('slack_bolt err', e)
