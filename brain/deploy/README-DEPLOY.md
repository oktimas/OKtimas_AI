# 🚀 DEPLOY PACK — brain

Ye package OKTIMAS Deploy Engine ne banaya (values/credentials NAHI
andar — sirf safely structure). 

## A) Railway (free tier)
1. railway.app par account (GitHub se login easy)
2. 'New Project → Deploy from GitHub feature' — requirements.txt + railway.json
   pehle se andar hain (NIXPACKS builder auto-detect)
3. Railway dashboard → Variables → .env.example ki keys manually add karo
   (values tum apne .env se lo — pack ne values STRIP kiye hain)

## B) PythonAnywhere (free tier)
1. pythonanywhere.com → Files → upload brain_deploy.zip → unzip
2. Web tab → Add new web app → Manual configuration → Python 3.10
3. Source: /home/<user>/brain; WSGI entry point deploy/a2a_integration.py follow karo
4. Tasks → scheduled job (agar always-on bot hai to console)
5. .env ke values Web → Environment variables mein add karo

## C) Local chain check
python -m py_compile a2a_integration.py  ← fail ho to pehle khud theek karo
