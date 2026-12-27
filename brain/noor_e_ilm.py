"""
NOOR-e-ILM v1.0 — ISLAMI DIN ENGINE (World-Class, 100% Offline)
==============================================================
"Din par sab kuch" — har waqt pata ho:
  - Aaj ki Hijri tarikh (tabular calendar, ±1 din moon-sighting se)
  - Aaj ka din ka mauqa (Jumma, Gyarhween, Shab-e-Barat...)
  - Aaj kisi Wali ka Urs hai ya nahi
  - Kisi bhi Wali/Alim ka profile (laqab, silsila, urs, kitabein)
  - "Is din kya hua tha" — Islamic on-this-day
  - Gregorian <-> Hijri conversion
Maslak: Ahl-e-Sunnat wal Jama'at. Adaab ke saath jawab.
"""
import re
import math
from datetime import date

# ============================================================
# HIJRI CALENDAR (tabular/civil — arithmetic, ±1 din)
# ============================================================
_EPOCH = 1948439.5  # 16 July 622 CE (Jumma)

HIJRI_MONTHS = ["Muharram", "Safar", "Rabi-ul-Awwal", "Rabi-us-Sani",
                "Jamadi-ul-Awwal", "Jamadi-us-Sani", "Rajab", "Shaban",
                "Ramzan", "Shawwal", "Zilqada", "Zilhijja"]
UR_DAYS = ["Itwaar", "Peer", "Mangal", "Budh", "Jumeraat", "Jumma", "Hafta"]


def _g2jd(y, m, d):
    return date(y, m, d).toordinal() + 1721424.5


def _jd2g(jd):
    return date.fromordinal(int(math.floor(jd - 1721424.5)))


def _i2jd(y, m, d):
    return (d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354 +
            math.floor((3 + 11 * y) / 30) + _EPOCH - 1)


def _jd2i(jd):
    y = math.floor((30 * (jd - _EPOCH) + 10646) / 10631)
    m = min(12, math.ceil((jd - (29 + _i2jd(y, 1, 1))) / 29.5) + 1)
    d = int(jd - _i2jd(y, m, 1)) + 1
    return int(y), int(m), int(d)


def gregorian_to_hijri(y=None, m=None, d=None):
    if y is None:
        t = date.today()
        y, m, d = t.year, t.month, t.day
    return _jd2i(_g2jd(y, m, d))


def hijri_to_gregorian(hy, hm, hd):
    return _jd2g(_i2jd(hy, hm, hd))


def today_info():
    t = date.today()
    hy, hm, hd = gregorian_to_hijri()
    return {
        "greg": f"{t.day} {t.strftime('%B')} {t.year}",
        "hijri": f"{hd} {HIJRI_MONTHS[hm-1]} {hy} hijri",
        "day": UR_DAYS[t.weekday()],
        "hy": hy, "hm": hm, "hd": hd, "weekday": t.weekday(),
    }


# ============================================================
# KHAAS ISLAMI TARIKHEIN (Hijri month, day) -> (naam, tafseel)
# ============================================================
SPECIAL_DATES = {
    (1, 1): ("🕌 Naya Hijri Saal", "1 Muharram — Hijri calendar ka aaghaz, Muharram ke roze ki fazilat"),
    (1, 10): ("🖤 Yaum-e-Ashura", "10 Muharram — Karbala ka waqia, Imam Hussain (Razi Allahu Anhu) ki shahadat. Ashure ke roze ki badi fazilat"),
    (1, 5): ("🤍 Urs — Baba Farid Ganj Shakar (R.A.)", "5 Muharram — Pakpattan Shareef"),
    (2, 14): ("💚 Urs — Shah Abdul Latif Bhittai (R.A.)", "14 Safar — Bhit Shah, Sindh"),
    (2, 20): ("📿 Urs — Data Ganj Bakhsh (R.A.)", "20 Safar — Lahore Shareef, 'Kashf-ul-Mahjub' ke musannif"),
    (2, 25): ("⭐ Urs — Aala Hazrat Imam Ahmed Raza Khan (R.A.)", "25 Safar — Bareilly Shareef, 'Fatawa Razawiyya' aur 'Kanzul Iman' ke musannif"),
    (3, 8): ("🌹 Urs — Hazrat Mian Mir (R.A.)", "8 Rabi-ul-Awwal — Lahore"),
    (3, 12): ("🎉 Eid Milad-un-Nabi ﷺ", "12 Rabi-ul-Awwal — Aaqa ﷺ ki wiladat ka din"),
    (3, 18): ("🤍 Urs — Khwaja Nizamuddin Auliya 'Mehboob-e-Ilahi' (R.A.)", "18 Rabi-ul-Awwal — Delhi"),
    (4, 11): ("🌟 GYARHWEEN SHAREEF", "11 Rabi-us-Sani — Huzoor Ghaus-e-Azam Sheikh Abdul Qadir Jilani (R.A.) ka Urs. Baghdad Shareef"),
    (6, 1): ("💚 Urs — Sultan Bahu (R.A.)", "1 Jamadi-us-Sani — Jhang, 'Abyat-e-Bahu' ke musannif"),
    (7, 6): ("🌹 Urs — Khwaja Moinuddin Chishti 'Gharib Nawaz' (R.A.)", "6 Rajab — Ajmer Shareef"),
    (7, 27): ("✨ Shab-e-Miraj", "27 Rajab — Meraj-un-Nabi ﷺ ka mubarak waqia"),
    (8, 15): ("🌙 Shab-e-Barat", "15 Shaban — Bakhshish ki raat, nafli ibadat aur istighfar"),
    (8, 18): ("❤️ Urs — Lal Shahbaz Qalandar (R.A.)", "18 Shaban — Sehwan Shareef"),
    (9, 1): ("🌙 Ramzan Sharif ka Aaghaz", "1 Ramzan — Roza rakhne ki niyat"),
    (9, 27): ("🌌 Laylatul Qadr", "27 Ramzan — Hazaar mahine se behtar raat"),
    (10, 1): ("🎊 Eid-ul-Fitr", "1 Shawwal — Ramzan ke rozon ke bad Eid"),
    (12, 9): ("🕋 Yaum-e-Arafat", "9 Zilhijja — Hajj ka din, roze ki fazilat"),
    (12, 10): ("🐑 Eid-ul-Adha", "10 Zilhijja — Qurbani ka din, Hazrat Ibrahim (A.S.) ki sunnat"),
}

WEEKDAY_NOTES = {
    0: "Itwaar — Silsila-e-Chishtiya ke mashaheer ka din",
    1: "Peer — Rasoolullah ﷺ ki wiladat ka din; nafl roze ki fazilat",
    2: "Mangal — Hazrat Fatima Zahra (Razi Allahu Anha) ki shahadat ka din",
    3: "Budh — Awliya-e-Kiraam ke Urs ka din",
    4: "Jumeraat — nafl roza aur Shab-e-Jumma ki tayyari",
    5: "Jumma — JUMMA-TUL-MUBARAK! Sunnatein: Surah Kahf, durood, dua ki ghaira",
    6: "Hafta — Awliya ka din, sadqa ki fazilat",
}

DAILY_WAZIFA = {
    5: "Jumma ka wazifa: Surah Al-Kahf tilawat, kasrat-e-durood, aur darud-e-taaj",
    4: "Shab-e-Jumma: 100x Durood Shareef, 100x Astaghfar",
    1: "Peer ke din: 2 nafl + kasrat-e-durood (wiladat ka din)",
}


# ============================================================
# AWLIYA ALLAH — KNOWLEDGE BASE (naam -> profile)
# keys: chhote keywords se fuzzy match hota hai
# ============================================================
AWLIYA = [
    {"keys": ["gaus", "ghaus", "gauspak", "gaus pak", "ghaus pak", "abdl qadir", "abdul qadir", "jilani", "gilani"],
     "name": "Huzoor Ghaus-e-Azam Sheikh Abdul Qadir Jilani", "laqab": "Ghaus-ul-Azam, Mohiyuddin, Sarkar-e-Baghdad",
     "silsila": "Qadriya (Bani isi se)", "city": "Baghdad Shareef",
     "wiladat": "470 Hijri (1 Ramzan-ul-Mubarak)", "urs": "11 Rabi-us-Sani (Gyarhween Shareef)",
     "nasab": "Hazrat Ali (R.A.) aur Imam Hasan (R.A.) se",
     "books": "Ghunyat-ut-Talibeen, Futuh-ul-Ghaib, Al-Fath-ur-Rabbani, Jala-ul-Khatir",
     "info": "Tamam awliya ke sardar. 'Mere qadam ke neeche har wali ki gardaan hai' — karamat-e-kubra. Ilm, tawakkul aur muhabbat-e-Rasool ﷺ ke imam."},
    {"keys": ["moinuddin", "chishti", "garib nawaz", "garibnawaz", "ajmer"],
     "name": "Hazrat Khwaja Moinuddin Hasan Chishti", "laqab": "Gharib Nawaz, Sultan-ul-Hind",
     "silsila": "Chishtiya", "city": "Ajmer Shareef",
     "wiladat": "530 Hijri (Chishti, Afghanistan)", "urs": "6 Rajab",
     "books": "Anis-ul-Arwahin",
     "info": "Islam ko Hindustan mein phailane wale buzurg. 'Sab se pehle darwaza kholo, phir namaz parho' — ilm-o-muhabbat ke imam."},
    {"keys": ["nizamuddin", "mehboob", "dehlvi"],
     "name": "Hazrat Khwaja Nizamuddin Auliya", "laqab": "Mehboob-e-Ilahi, Sultan-ul-Mashaikh",
     "silsila": "Chishtiya", "city": "Delhi",
     "wiladat": "1238 CE", "urs": "18 Rabi-ul-Awwal",
     "books": "Fawa'id-ul-Fuad (malfuzat)",
     "info": "Amir Khusro ke peer-o-murshid. 'Aulia Allah ki muhabbat iman hai' ke murabbi."},
    {"keys": ["data", "ganj bakhsh", "ganjbakhsh", "hujwiri", "ali hujwiri"],
     "name": "Hazrat Data Ganj Bakhsh Ali Hujwiri", "laqab": "Data Ganj Bakhsh",
     "silsila": "Junaidiya (fanne Suhrawardi ke qareeb)", "city": "Lahore Shareef",
     "wiladat": "990 CE (Ghazni)", "urs": "20 Safar",
     "books": "Kashf-ul-Mahjub (pehli Urdu/Persian tasawwuf ki kitaab)",
     "info": "Lahore ke daata — 'jo kuch diya Ganj Bakhsh ne'. Hindustan mein tasawwuf ki bunyaad rakhne wale."},
    {"keys": ["lal shahbaz", "qalandar", "sehwan", "usman marwandi"],
     "name": "Hazrat Lal Shahbaz Qalandar", "laqab": "Lal Shahbaz Qalandar",
     "silsila": "Qalandari", "city": "Sehwan Shareef (Sindh)",
     "wiladat": "1177 CE", "urs": "18 Shaban",
     "books": "Abyat-e-farsi",
     "info": "Dam mast qalandar! Ali Ali ke diwane — Sindh ke sab se bade wali."},
    {"keys": ["aala hazrat", "ahmed raza", "ahmad raza", "razavi", "bareilly"],
     "name": "Aala Hazrat Imam Ahmed Raza Khan", "laqab": "Aala Hazrat, Mujaddid-e-Deen-o-Millat",
     "silsila": "Qadriya (Razavi)", "city": "Bareilly Shareef",
     "wiladat": "14 June 1856", "urs": "25 Safar",
     "books": "Fatawa Razawiyya (30 jild), Kanzul Iman, Hada'iq-e-Bakhshish",
     "info": "Ahl-e-Sunnat ke mujaddid. 1000+ kitaabein, ilm-e-fiqh, mantiq, astronomy, na'at — har field mein imam."},
    {"keys": ["sultan bahu", "bahu"],
     "name": "Hazrat Sultan Bahu", "laqab": "Sultan-ul-Arifeen",
     "silsila": "Qadriya (Sarwari)", "city": "Jhang (Shorkot)",
     "wiladat": "1630 CE (Shorkot)", "urs": "1 Jamadi-us-Sani",
     "books": "Abyat-e-Bahu, Ain-ul-Faqr",
     "info": "'Hu' ka zikr — 'Abyat' mein ishq-e-Haq ki boliyan. Qadri silsile ke Sindh-Punjab ke imam."},
    {"keys": ["bullay", "bulleh", "bulla", "kasur"],
     "name": "Hazrat Baba Bulleh Shah", "laqab": "Sheikh Ibrahim (bait ke baad)",
     "silsila": "Qadriya (via Shah Inayat)", "city": "Kasur",
     "wiladat": "1680 CE", "urs": "10 Muharram",
     "books": "Kafian, Abyat",
     "info": "Punjabi Sufi shayar — 'Tere ishq nachaya kar thaiya thaiya'. Ishq-e-Haq ka alam bardar."},
    {"keys": ["baba farid", "farid ganj", "ganj shakar", "pakpattan", "fariduddin"],
     "name": "Hazrat Baba Fariduddin Ganj Shakar", "laqab": "Ganj Shakar",
     "silsila": "Chishtiya", "city": "Pakpattan Shareef",
     "wiladat": "569 Hijri (Kothwal, Multan)", "urs": "5 Muharram",
     "books": "Fawaid-ul-Fuad mein malfuzat",
     "info": "Chishti silsile ka pehla Hindustani imam. 12 saal chulhe par baith kar mujahida."},
    {"keys": ["mian mir", "mir mohammed"],
     "name": "Hazrat Mian Mir", "laqab": "Muso Sahab, Sultan-ul-Arifeen (Lahore)",
     "silsila": "Qadriya", "city": "Lahore",
     "wiladat": "1550 CE (Sehwan)", "urs": "8 Rabi-ul-Awwal",
     "books": "-",
     "info": "Dara Shikoh ke peer. Harmandir Sahib (Amritsar) ki bunyaad unhi ke karam se — sabr-o-tawakkul ke imam."},
    {"keys": ["mehr ali", "golra", "pir mehr"],
     "name": "Hazrat Pir Mehr Ali Shah", "laqab": "Shams-ul-Ulama, Musleh-e-Millat",
     "silsila": "Chishtiya-Qadriya", "city": "Golra Shareef (Islamabad)",
     "wiladat": "1859 CE", "urs": "11 Safar",
     "books": "Saif-e-Chishtiyai, Mehr-e-Munir",
     "info": "Mirza Qadiani ke fitne ka ilmi radd karne wale imam. 'Gustakh-e-Rasool ki ek saza — sar tan se juda' unhi ka qaul."},
    {"keys": ["ghulam farid", "khwaja farid", "chachran"],
     "name": "Hazrat Khwaja Ghulam Farid", "laqab": "Sachal Sarmast ke hum-asr",
     "silsila": "Suhrawardi", "city": "Chachran (Rajanpur)",
     "wiladat": "1845 CE", "urs": "25 Safar",
     "books": "Diwan-e-Farid, Fawaid-ul-Fuad",
     "info": "Saraiki sufi shayar — 'Buleya Ishq dasaunda ae'. Ishq-e-Mustafa ﷺ ke alam bardar."},
    {"keys": ["shah latif", "latif", "bhittai", "bhitt shah"],
     "name": "Hazrat Shah Abdul Latif Bhittai", "laqab": "Shah-e-Bhittai",
     "silsila": "Soomra-Chishti", "city": "Bhit Shah (Sindh)",
     "wiladat": "1689 CE", "urs": "14 Safar",
     "books": "Shah Jo Risalo",
     "info": "Sindh ka sab se bara sufi shayar — Sindhi zaban ke wali. Sur Ramkali mein ishq-e-Haq."},
    {"keys": ["shah hussain", "madho lal"],
     "name": "Hazrat Shah Hussain", "laqab": "Madho Lal Hussain",
     "silsila": "Qadriya", "city": "Lahore",
     "wiladat": "1538 CE", "urs": "3 Rabi-ul-Awwal",
     "books": "Kafian (Punjabi)",
     "info": "Punjabi kafi ka bani — mela Chiraghan unhi ki yaad mein."},
    {"keys": ["bayazid", "bastami", "bistami"],
     "name": "Hazrat Bayazid Bistami", "laqab": "Sultan-ul-Arifeen (awwal)",
     "silsila": "Junaidiya (via Abu Ali Siya)", "city": "Bistam (Iran)",
     "wiladat": "188 Hijri", "urs": "16 Shaban",
     "books": "-",
     "info": "'Subhani ma a'zam shani' — fana-fi-Allah ka pehla imam."},
    {"keys": ["junaid", "baghdadi"],
     "name": "Hazrat Junaid Baghdadi", "laqab": "Sayyed-ut-Taaifa, Qazi-us-Sufiya",
     "silsila": "Junaidiya (khilafat nama Ghaus Pak ko)", "city": "Baghdad",
     "wiladat": "210 Hijri", "urs": "27 Rajab",
     "books": "-",
     "info": "Ilm aur hal ka imam — 'Tasawwuf ka rasta shariat ke baghair nahi'."},
    {"keys": ["rabia", "basri"],
     "name": "Hazrat Rabia Basri", "laqab": "Qudsiya",
     "silsila": "-", "city": "Basra",
     "wiladat": "95 Hijri (Basra)", "urs": "-",
     "books": "-",
     "info": "Ishq-e-mazaji se ishqi-haqiqi ki pehli raushan — 'Tera ishq hi mera chehra-o-zevar hai'."},
    {"keys": ["hasan basri"],
     "name": "Hazrat Hasan Basri", "laqab": "Imam-ul-Ulema",
     "silsila": "-", "city": "Basra",
     "wiladat": "21 Hijri (Madina)", "urs": "1 Rajab",
     "books": "-",
     "info": "Sahaba ke faiz se pale — 70+ Sahaba se ilm liya. Tazkiya-e-nafs ke imam."},
    {"keys": ["ibn arabi", "ibne arabi", "arabi"],
     "name": "Hazrat Sheikh Muhyuddin Ibn Arabi", "laqab": "Shaikh-ul-Akbar",
     "silsila": "-", "city": "Damishq",
     "wiladat": "560 Hijri (Murcia, Spain)", "urs": "22 Rabi-us-Sani",
     "books": "Futuhat-e-Makkiya, Fusus-ul-Hikam",
     "info": "Wahdat-ul-wujud ke imam — Andalusia se Damishq tak ilm ka safar."},
    {"keys": ["khusrau", "khusro", "amir khusrau"],
     "name": "Hazrat Amir Khusrau", "laqab": "Tuti-e-Hind",
     "silsila": "Chishtiya (Nizamuddin ke mureed)", "city": "Delhi",
     "wiladat": "1253 CE", "urs": "18 Shawwal",
     "books": "Diwan, Khamsa, masnaviyan",
     "info": "Qawwali ke bani — 'sufi ke zaban par Ali ka zikr' (Manqabat). Hindustani classical music ke bani."},
    {"keys": ["bahauddin", "naqshband", "bukhari"],
     "name": "Hazrat Bahauddin Naqshband Bukhari", "laqab": "Khwaja-e-Khwajagan",
     "silsila": "Naqshbandiya (Bani)", "city": "Bukhara",
     "wiladat": "718 Hijri", "urs": "3 Rabi-ul-Awwal",
     "books": "-",
     "info": "Naqshbandi silsile ke bani — 'khalwat dar anjuman' ka usool."},
    {"keys": ["ahmed sirhindi", "mujaddid", "imam rabbani"],
     "name": "Hazrat Imam Rabbani Mujaddid Alf-e-Sani", "laqab": "Mujaddid Alf-e-Sani",
     "silsila": "Naqshbandiya", "city": "Sirhind Shareef",
     "wiladat": "971 Hijri", "urs": "28 Safar",
     "books": "Maktubat-e-Imam Rabbani (3 jild)",
     "info": "Doosre hijri hazaar ke mujaddid — wahdat-ush-shuhud ke imam. Deen-e-Ilahi ke radd mein qaid ki sazai."},
    {"keys": ["bahauddin zakariya", "multani", "shah rukn", "rukn-e-alam", "suhraward"],
     "name": "Hazrat Sheikh Bahauddin Zakariya Multani / Shah Rukn-e-Alam", "laqab": "Sheikh-ul-Islam / Rukn-e-Alam",
     "silsila": "Suhrawardiya", "city": "Multan",
     "wiladat": "578 Hijri", "urs": "7 Safar",
     "books": "-",
     "info": "Suhrawardi silsile ka Hindustan mein imam — Multan ki goad mein dono buzurg."},
    {"keys": ["ilyas", "attar", "qadri", "dawat", "madani"],
     "name": "Peer Syed Muhammad Ilyas Attar Qadri", "laqab": "Bani-e-Dawat-e-Islami",
     "silsila": "Qadriya (Attari)", "city": "Karachi (Faizan-e-Madina)",
     "wiladat": "1950 CE (Kunjah, Gujrat)", "urs": "- (Zaishan hain)",
     "books": "Fatawa Rizwiya ka 5-jildi sharh, 'Shan-e-Ilahi', Madani Muzakre",
     "info": "Dawat-e-Islami ke bani — duniya bhar mein 100+ mumalik mein Sunnaton ki nashr-o-isha'at."},
]


def find_wali(query):
    q = query.lower()
    best = None
    for w in AWLIYA:
        for k in w["keys"]:
            if k in q:
                best = w
                break
        if best:
            break
    return best


def wali_profile(w):
    return (f"{w['name']} (Rahmatullah Alaih)\n"
            f"Laqab: {w['laqab']}\n"
            f"Silsila: {w['silsila']}\n"
            f"Shehar: {w['city']}\n"
            f"Wiladat: {w['wiladat']}\n"
            f"Urs: {w['urs']}\n"
            f"Kitaabein: {w['books']}\n"
            f"Waqia/Taleemat: {w['info']}\n"
            f"— (Wallahu A'lam bis-Sawab)")


# ============================================================
# DAILY / ON-THIS-DAY / BRIEFING
# ============================================================
def on_this_day(hm=None, hd=None, hy=None):
    info = today_info()
    hm = hm or info["hm"]
    hd = hd or info["hd"]
    out = [f"📅 {hd} {HIJRI_MONTHS[hm-1]} — Islami tareekhein:"]
    evs = [(k, v) for k, v in SPECIAL_DATES.items() if k[0] == hm and k[1] == hd]
    # Urs jin ka din aaj ho (month, day) match
    for w in AWLIYA:
        u = w.get("urs", "-")
        m = re.match(r"(\d{1,2})\s+(\S+)", u)
        if m:
            d_, mn_ = int(m.group(1)), m.group(2)
            if mn_ == HIJRI_MONTHS[hm - 1] and d_ == hd:
                evs.append(((hm, hd), (f"🤍 Urs — {w['name']} (R.A.)", f"{w['city']}")))
    if evs:
        for _, (n, t) in evs:
            out.append(f"  • {n} — {t}")
    else:
        out.append("  • Koi khaas markazi waqia record nahi — phir bhi is din ki fateha-o-niyaz mustajab hai")
    return "\n".join(out)


def daily_briefing():
    i = today_info()
    lines = ["Bismillahir Rahmanir Raheem 🕌",
             f"Aaj: {i['greg']} ({i['day']})",
             f"Hijri: {i['hijri']}",
             "",
             WEEKDAY_NOTES.get(i["weekday"], "")]
    ev = SPECIAL_DATES.get((i["hm"], i["hd"]))
    if ev:
        lines += ["", f"🌟 AAJ KA KHAAS DIN: {ev[0]}", ev[1]]
    # aj kisi ka urs?
    urs_today = [w for w in AWLIYA
                 if re.match(r"(\d{1,2})\s+" + HIJRI_MONTHS[i["hm"] - 1], w.get("urs", "-"))
                 and int(re.match(r"(\d{1,2})", w["urs"]).group(1)) == i["hd"]]
    for w in urs_today:
        lines += ["", f"🤍 AAJ {w['name']} (R.A.) KA URS HAI — {w['city']}",
                  f"   Fateha-o-niyaz ka tareeqa: Surah Fatiha + Surah Ikhlas 11 martaba + durood, phir wasila se niyaz."]
    wz = DAILY_WAZIFA.get(i["weekday"])
    lines += ["", f"Aaj ka wazifa: {wz}" if wz else "Aaj ka wazifa: 100x Durood Shareef + 100x Astaghfar",
              "", "Wallahu A'lam bis-Sawab."]
    return "\n".join(lines)


# ============================================================
# COMMAND DISPATCHER
# ============================================================
_G2H = re.compile(r"(\d{1,2})[ /-](\d{1,2})[ /-](\d{4})\s*(?:ko\s+)?hijri", re.I)
_H2G = re.compile(r"(\d{1,2})\s+([a-zA-Z][a-zA-Z .-]{1,30}?)\s+(\d{3,4})", re.I)


def islamic_command(text):
    t = text.lower().strip()
    now = today_info()

    # --- aaj ka din / tarikh ---
    if any(k in t for k in ["aaj kya tarikh", "aaj ki tarikh", "aaj ka din",
                            "din kya hai", "tareekh kya", "tarikh kya",
                            "aaj konsa din", "aaj kaun sa din", "kya chal raha"]):
        return daily_briefing()

    # --- hijri mahina / mauqa ---
    if "hijri" in t or "gregorian" in t or "badlo" in t or "convert" in t:
        m = _G2H.search(t)
        if m:
            d_, mo_, y_ = int(m.group(1)), int(m.group(2)), int(m.group(3))
            hy, hm, hd = gregorian_to_hijri(y_, mo_, d_)
            return (f"📅 {d_}/{mo_}/{y_} gregorian = {hd} {HIJRI_MONTHS[hm-1]} {hy} hijri\n"
                    f"(Tabular calendar — moon-sighting se ±1 din farq ho sakta hai)")
        m2 = _H2G.search(t)
        if m2 and any(k in t for k in ["badlo", "convert", "bata", "gregorian", "hijri"]):
            hd_, mname, hy_ = int(m2.group(1)), m2.group(2).lower(), int(m2.group(3))
            mnorm = mname.replace("-", " ").strip()
            for i, mn in enumerate(HIJRI_MONTHS, 1):
                mn_n = mn.lower().replace("-", " ")
                if mnorm in mn_n or mn_n in mnorm:
                    g = hijri_to_gregorian(hy_, i, hd_)
                    return f"📅 {hd_} {mn} {hy_} hijri ≈ {g.strftime('%d %B %Y')} (gregorian, ±1 din)"
        if "hijri" in t:
            return daily_briefing()

    # --- urs aaj / kiska urs ---
    if "urs" in t and any(k in t for k in ["aaj", "kiska", "kaun", "kya"]):
        hits = [w for w in AWLIYA
                if re.match(r"(\d{1,2})\s+" + HIJRI_MONTHS[now["hm"] - 1], w.get("urs", "-"))
                and int(re.match(r"(\d{1,2})", w["urs"]).group(1)) == now["hd"]]
        if hits:
            return "Aaj ye Urs hain:\n" + "\n".join(
                f"  🤍 {w['name']} (R.A.) — {w['city']} | Urs: {w['urs']}" for w in hits)
        return (f"Aaj ({now['hijri']}) kisi bade Wali ka Urs record nahi hai.\n"
                f"Agla qareebi Urs: " + next(
                    (f"{w['name']} — {w['urs']} ({w['city']})" for w in AWLIYA
                     if not w["urs"].startswith("-")), "-"))

    # --- gyarhween ---
    if any(k in t for k in ["gyarhween", "gyarahween", "11 rabi", "gyarween"]):
        is_today = (now["hm"] == 4 and now["hd"] == 11)
        w = AWLIYA[0]
        if is_today:
            head = "🌟 AAJ GYARHWEEN SHAREEF HAI! 11 Rabi-us-Sani — " + w["name"] + " (R.A.) ka Urs hai."
        else:
            head = (f"Aaj Gyarhween nahi hai — aaj {now['hd']} {HIJRI_MONTHS[now['hm']-1]} hai.\n"
                    "Gyarhween 11 Rabi-us-Sani ko hai.")
        return (head + "\n\n"
                "Usool: Surah Fatiha + 11x Surah Ikhlas + kasrat-e-durood, "
                "phir Ghaus Pak (R.A.) ki fateha niyaz ke saath. "
                "Kitaab: Futuh-ul-Ghaib, Ghunyat-ut-Talibeen.")

    # --- shab/eid checks ---
    for key, name in [("shab-e-barat", (8, 15)), ("shab-e-miraj", (7, 27)),
                      ("miraj", (7, 27)), ("barat", (8, 15)),
                      ("eid milad", (3, 12)), ("milad", (3, 12)),
                      ("ashura", (1, 10)), ("eid-ul-fitr", (10, 1)),
                      ("eid-ul-adha", (12, 10)), ("qadr", (9, 27)),
                      ("arafat", (12, 9)), ("ramzan ka pehla", (9, 1))]:
        if key in t:
            mm, dd = name
            is_today = (now["hm"] == mm and now["hd"] == dd)
            ev = SPECIAL_DATES.get((mm, dd), (key.title(), ""))[0]
            if is_today:
                return f"{'🌟' if 'shab' in key or 'qadr' in key else '🎉'} AAJ {ev.upper()} HAI!\n{SPECIAL_DATES.get((mm, dd), ('',''))[1]}"
            return (f"Aaj nahi — aaj {now['hd']} {HIJRI_MONTHS[now['hm']-1]} hai.\n"
                    f"{ev} {dd} {HIJRI_MONTHS[mm-1]} ko hai (taqreeban "
                    f"{hijri_to_gregorian(now['hy'], mm, dd).strftime('%d %B %Y')} is saal).")

    # --- is din kya hua / on this day ---
    if any(k in t for k in ["is din kya", "is din kya hua", "aj ke din", "aaj ke din kya",
                            "on this day", "aaj ki tareekh par", "islami on this day"]):
        return on_this_day()

    # --- wazifa ---
    if "wazifa" in t and any(k in t for k in ["aaj", "aj ka", "rozana", "daily"]):
        wz = DAILY_WAZIFA.get(now["weekday"], "100x Durood Shareef + 100x Astaghfar")
        return f"Aaj ({now['day']}, {now['hijri']}) ka wazifa:\n  {wz}\nFazilat ke liye: Faza'il-e-A'amaal ka mutala'a.\nWallahu A'lam."

    # --- wali lookup: "X kaun hai", "X ke laqab" ---
    if any(k in t for k in ["kaun", "laqab", "kon he", "kon hai", "karamat",
                            "kitab", "silsila", "wisal", "urs kab", "kahan"]) or find_wali(t):
        w = find_wali(t)
        if w:
            return wali_profile(w)

    # --- khaas mahino ki info ---
    for i, mn in enumerate(HIJRI_MONTHS, 1):
        if mn.lower() in t and any(k in t for k in ["mahina", "month", "khaas", "fazilat", "kyun"]):
            evs = [f"{k[1]} {mn}: {v[0]}" for k, v in SPECIAL_DATES.items() if k[0] == i]
            return (f"🕌 {mn} — khaas tareekhein:\n" +
                    ("\n".join("  • " + e for e in sorted(evs)) if evs else "  • (record nahi)") +
                    "\nWallahu A'lam.")

    return None  # is command ne nahi pakda — LLM ko bhejo


if __name__ == "__main__":
    print(daily_briefing())
    print()
    print(on_this_day())
    print()
    w = find_wali("gauspak kaun hai")
    print(wali_profile(w) if w else "wali nahi mila")
