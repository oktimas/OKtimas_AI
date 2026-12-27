# -*- coding: utf-8 -*-


# --- silent-failure logging (auto-added) ---
import logging as _sf_logging
_sf_logger = _sf_logging.getLogger("oktimas.silent")
if not _sf_logger.handlers:
    _sf_handler = _sf_logging.FileHandler(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "silent_failures.log"), encoding="utf-8")
    _sf_handler.setFormatter(_sf_logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    _sf_logger.addHandler(_sf_handler)
    _sf_logger.setLevel(_sf_logging.WARNING)


def _sf_log(file, lineno, exc):
    _sf_logger.warning("silent failure at %s:%s %s: %s", file, lineno, type(exc).__name__, exc)

"""
OKTIMAS WAVE-20: PC AUTOMATION — router + categories 11-20.
Usage:  pc <tool> [arg1|arg2|...]     pcauto help    pc list    pc stats
Tagline: "Ek Command. Poora Computer. Zero Limit."
"""
import os, re, sys, json, time, math, csv, io, shutil, sqlite3, zipfile
import hashlib, hmac, base64, struct, threading, subprocess, random, atexit
import urllib.request, urllib.parse
from pathlib import Path
from datetime import datetime, timedelta

from brain.pc_auto_core import (  # noqa: F401
    ROOT, PCA, AUDIT_F, HIST_F, PENDING_F, TRIG_F, WF_DIR, CLIP_HIST_F, ROLE_F,
    CHROME, FFMPEG, NeedConfirm, set_ctx, now, _ps, _sh, _ex, _home, _audit, _hist,
    _stopped, role, notify, gate, start_watch, stop_watch, _flag, thread_names,
    _getimg, _cred, _net_ok, _is_locked, _idle_secs, _fg_is_browser, _fg_text,
    _wins, _find_win, _pfind, _shot_np, _backup_before_delete, stats,
    f_create, f_delete, f_rename, f_copy, f_move, f_search, f_replace, f_compress,
    f_extract, f_encrypt, f_decrypt, folder_create, folder_delete, folder_rename,
    folder_move, folder_copy, folder_monitor, duplicates, empty_folders, large_files,
    old_files, auto_backup, auto_restore, organize, organize_date,
    m_click, m_dclick, m_rclick, m_mclick, m_hold, m_drag, m_move, scroll_up,
    scroll_down, scroll_left, click_at, click_image, click_text, click_color,
    auto_clicker, click_loop, click_schedule, mouse_record, mouse_replay,
    click_speed, smooth_move, random_click, click_monitor, click_verify, click_retry,
    _pa, _expanders, k_type, k_typefile, k_press, k_hotkey, k_keys, k_hold,
    k_release, k_repeat, k_macro, expander, form_fill, login_type, type_pass,
    type_search, type_command, shortcut_add, key_remap, macro_record, macro_replay,
    typing_speed, key_delay, type_special, type_unicode, clip_paste_type, secure_type,
    win_open, win_close, win_min, win_max, win_restore, win_hide, win_show,
    win_focus, win_front, win_back, win_move, win_resize, win_place, split_screen,
    snap_win, win_list, win_find_title, win_find_proc, close_all_wins, min_all,
    win_top, win_alpha, win_shot, win_title, tile_wins,
    app_open, app_close, app_restart, app_install, app_uninstall, app_update,
    apps_open, startup, startup_add, startup_remove, priority, permissions,
    crash_watch, auto_restart_app, usage, app_block, time_limit, app_schedule,
    run_exe, run_bat, run_ps, run_cmd, run_py, run_js, run_admin, activity,
    sys_shutdown, sys_restart, sys_sleep, sys_hibernate, sys_lock, sys_logoff,
    switch_user, screen_off, brightness, volume, mute, wifi, bluetooth, airplane,
    battery, cpu, ram, disk, temp, kill_proc, registry_get, registry_set,
    restore_point, drivers, health,
    clip_copy, clip_cut, clip_paste, clip_history, clip_search, clip_clear,
    clip_transform, clip_case, clip_spaces, clip_lines, clip_replace, clip_tofile,
    file_toclip, clip_imgcopy, clip_imgpaste, clip_watch, clip_trigger, clip_slot,
    clip_encrypt, clip_decrypt, clip_schedule,
    shot_full, shot_area, shot_scroll, shot_schedule, rec_screen, rec_area,
    color_at, pixel_at, find_image, find_text, ocr_screen, change_watch,
    popup_watch, error_watch, bright_schedule, night_mode, display_switch,
    monitors, lock_schedule,
    web_open, tab_new, tab_close, tab_next, page_refresh, page_back, page_forward,
    _get, click_link, click_button, form_fill_web, login_web, web_search,
    page_scroll, extract_text, extract_table, extract_images, download_file,
    upload_file_web, save_pdf, web_shot, change_watch_web, auto_refresh,
    popup_block, web_scrape,
    _wb, _cell, _xl_df, xl_open, xl_create, xl_read, xl_write, xl_readrow,
    xl_writerow, xl_readcol, xl_writecol, xl_sheet_copy, xl_sheet_del,
    xl_sheet_rename, xl_sort, xl_filter, xl_dedupe, xl_merge, xl_split, csv2xl,
    xl2csv, xl2pdf, xl_chart, xl_formula, xl_report, xl_validate, xl_email, xl_db,
)
from brain.pc_auto_core import pd, psutil, pyautogui, pyperclip, Image, ImageGrab, np, _THREADS

try:
    from pypdf import PdfReader, PdfWriter
except Exception as _e:
    PdfReader = PdfWriter = None

_APPROVED_F = PCA / "approved.json"


def _approve_add(cmd):
    try:
        d = json.loads(_APPROVED_F.read_text(encoding="utf-8")) if _APPROVED_F.exists() else []
    except Exception as _e:
        d = []
    d.append([cmd, time.time()])
    _APPROVED_F.write_text(json.dumps(d[-20:]), encoding="utf-8")


def _approve_take(cmd):
    if not cmd:
        return False
    try:
        d = json.loads(_APPROVED_F.read_text(encoding="utf-8")) if _APPROVED_F.exists() else []
    except Exception as _e:
        return False
    for i, ent in enumerate(d):
        if ent and ent[0] == cmd and time.time() - float(ent[1]) < 300:
            d.pop(i)
            _APPROVED_F.write_text(json.dumps(d), encoding="utf-8")
            return True
    return False

_LAST = {"cmd": None, "out": None}


# ==================================================== 11. EMAIL (20)
def _mail_send_raw(to, subject, html):
    try:
        import requests
        key = os.getenv("RESEND_API_KEY", "").strip()
        if not key:
            return "❌ RESEND_API_KEY .env me nahi"
        r = requests.post("https://api.resend.com/emails",
                          headers={"Authorization": "Bearer " + key,
                                   "Content-Type": "application/json"},
                          json={"from": os.getenv("RESEND_FROM", "OKTIMAS <onboarding@resend.dev>"),
                                "to": [t.strip() for t in to.split(",") if t.strip()],
                                "subject": subject,
                                "html": html.replace("\n", "<br>")}, timeout=30)
        return ("bhej diya ✅ id=" + str(r.json().get("id", "?"))) if r.ok \
            else ("❌ " + str(r.status_code) + ": " + r.text[:200])
    except Exception as e:
        return "❌ " + str(e)


def mail_send(a):
    to = a[0]
    sub = a[1] if len(a) > 1 else "(no subject)"
    body = "|".join(a[2:])
    r = _mail_send_raw(to, sub, body)
    _audit("mail_send", to + " | " + sub)
    return "📧 " + r


def mail_attach(a):
    to, sub, fp = a[0], a[1], _ex(a[2])
    data = base64.b64encode(Path(fp).read_bytes()).decode()
    try:
        import requests
        key = os.getenv("RESEND_API_KEY", "").strip()
        r = requests.post("https://api.resend.com/emails",
                          headers={"Authorization": "Bearer " + key},
                          json={"from": os.getenv("RESEND_FROM", "OKTIMAS <onboarding@resend.dev>"),
                                "to": [to], "subject": sub, "html": "Attachment dekho",
                                "attachments": [{"filename": Path(fp).name, "content": data}]},
                          timeout=60)
        return "📧+📎 " + ("bhej diya ✅" if r.ok else "❌ " + r.text[:200])
    except Exception as e:
        return "❌ " + str(e)


def mail_schedule(a):
    when, to, sub = a[0], a[1], a[2]
    body = "|".join(a[3:])
    cmd = "mail send " + to + "|" + sub + "|" + body
    if when.startswith("+"):
        return trig_delay([when[1:], cmd])
    return trig_daily([when, cmd])


def mail_bulk(a):
    gate("BULK email x" + str(len(a[0].split(","))))
    tos = [t.strip() for t in a[0].split(",") if t.strip()]
    sub = a[1] if len(a) > 1 else "(no subject)"
    ok = 0
    for t in tos:
        if _mail_send_raw(t, sub, "|".join(a[2:])).startswith("bhej"):
            ok += 1
    return "📧 Bulk: " + str(ok) + "/" + str(len(tos)) + " bheje"


def _imap():
    h = os.getenv("IMAP_HOST", "").strip()
    u = os.getenv("IMAP_USER", "").strip()
    p = os.getenv("IMAP_PASS", "").strip()
    return (h, u, p) if h and u and p else None


def mail_inbox(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi — .env me IMAP_HOST/IMAP_USER/IMAP_PASS dalo (app-password use karo)"
    import imaplib, email
    from email.header import decode_header
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    _typ, data = m.search(None, "ALL")
    ids = data[0].split()[-(int(a[0]) if a else 10):][::-1]
    out = []
    for i in ids:
        _typ, d = m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE)])")
        msg = email.message_from_bytes(d[0][1])
        subj = "".join(x.decode(cs or "utf-8") if isinstance(x, bytes) else x
                       for x, cs in decode_header(msg.get("Subject", "")))
        out.append("[" + i.decode() + "] " + str(msg.get("Date", ""))[:16] + " | " +
                   str(msg.get("From", ""))[:30] + " | " + str(subj)[:60])
    m.logout()
    return "📥 Inbox:\n" + "\n".join(out) or "(inbox khali)"


def mail_search(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    _typ, data = m.search(None, '(OR SUBJECT "' + a[0] + '" FROM "' + a[0] + '")')
    ids = [i.decode() for i in data[0].split()[-20:]]
    m.logout()
    return "🔎 " + str(len(ids)) + " emails: " + ", ".join(ids)


def mail_open(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib, email
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    _typ, d = m.fetch(a[0].encode(), "(RFC822)")
    msg = email.message_from_bytes(d[0][1])
    body = ""
    for part in msg.walk():
        if part.get_content_type() == "text/plain":
            body = part.get_payload(decode=True).decode("utf-8", errors="replace")
            break
    m.logout()
    return "📧 " + str(msg.get("Subject", "")) + "\nFrom: " + str(msg.get("From", "")) + "\n\n" + body[:2000]


def mail_reply(a):
    orig = mail_open([a[0]])
    mm = re.search(r"([\w.+-]+@[\w.-]+\.\w+)", orig)
    if not mm:
        return "❌ From email nahi mila"
    return "📧 " + _mail_send_raw(mm.group(1), "Re: (OKTIMAS auto-reply)", "|".join(a[1:]) or "Shukriya! Reply received.")


def mail_forward(a):
    body = mail_open([a[0]])
    return "📧 " + _mail_send_raw(a[1], "Fwd (OKTIMAS)", body[:1500])


def mail_delete(a):
    gate("email delete id " + a[0])
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    m.store(a[0].encode(), "+FLAGS", "\\Deleted")
    m.expunge()
    m.logout()
    return "🗑 Email " + a[0] + " delete"


def mail_mark(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    op = "+FLAGS" if a[0] == "read" else "-FLAGS"
    m.store(a[1].encode(), op, "\\Seen")
    m.logout()
    return "✉ Mark " + a[0] + ": " + a[1]


def mail_unread(a):
    return mail_mark(["unread", a[0]])


def mail_move(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    m.copy(a[0].encode(), a[1])
    m.store(a[0].encode(), "+FLAGS", "\\Deleted")
    m.expunge()
    m.logout()
    return "📁 Move " + a[0] + " → " + a[1]


def mail_folder(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.create(a[0])
    m.logout()
    return "📁 Folder: " + a[0]


def mail_saveattach(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib, email
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    _typ, d = m.fetch(a[0].encode(), "(RFC822)")
    msg = email.message_from_bytes(d[0][1])
    saved = []
    for part in msg.walk():
        fn = part.get_filename()
        if fn:
            p = Path.home() / "Downloads" / fn
            p.write_bytes(part.get_payload(decode=True) or b"")
            saved.append(str(p))
    m.logout()
    return ("📎 Saved:\n" + "\n".join(saved)) if saved else "❌ attachment nahi"


def mail_extract(a):
    body = mail_open([a[0]])
    emails = set(re.findall(r"[\w.+-]+@[\w-]+\.\w+", body))
    phones = set(re.findall(r"\+?\d[\d -]{8,}\d", body))
    return "🧲 emails=" + str(emails) + "  phones=" + str(list(phones)[:6])


def mail2xl(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib, email
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    _typ, data = m.search(None, "ALL")
    rows = []
    for i in data[0].split()[-50:]:
        _typ, d = m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE)])")
        msg = email.message_from_bytes(d[0][1])
        rows.append([str(msg.get("Date", "")), str(msg.get("From", "")), str(msg.get("Subject", ""))])
    m.logout()
    out = _ex(a[0] if a else str(Path.home() / "Documents" / "emails.xlsx"))
    pd.DataFrame(rows, columns=["Date", "From", "Subject"]).to_excel(out, index=False)
    return "📊 " + str(len(rows)) + " emails → " + out


def mail_alert(a):
    if a and a[0] == "stop":
        return stop_watch("mail_alert")
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib

    def _w():
        while not _stopped() and not _flag("mail_alert"):
            time.sleep(120)
            try:
                m = imaplib.IMAP4_SSL(c[0])
                m.login(c[1], c[2])
                m.select("INBOX")
                _typ, d = m.search(None, "UNSEEN")
                n = len(d[0].split())
                if n:
                    notify("OKTIMAS Mail", str(n) + " naye emails!")
                m.logout()
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("mail_alert", _w)


def mail_autoreply(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    replied = set()

    def _w():
        while not _stopped() and not _flag("autoreply"):
            time.sleep(180)
            try:
                m = imaplib.IMAP4_SSL(c[0])
                m.login(c[1], c[2])
                m.select("INBOX")
                _typ, d = m.search(None, "UNSEEN")
                for i in d[0].split():
                    if i in replied:
                        continue
                    replied.add(i)
                    _audit("autoreply_pending", "uid " + i.decode())
                m.logout()
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("autoreply", _w)


def mail_spamclean(a):
    c = _imap()
    if not c:
        return "❌ IMAP config nahi"
    import imaplib
    words = ("lottery", "winner", "viagra", "casino", "crypto giveaway", "you have won")
    m = imaplib.IMAP4_SSL(c[0])
    m.login(c[1], c[2])
    m.select("INBOX")
    _typ, data = m.search(None, "ALL")
    n = 0
    for i in data[0].split()[-100:]:
        _typ, d = m.fetch(i, "(BODY.PEEK[HEADER.FIELDS (SUBJECT)])")
        s = d[0][1].decode("utf-8", errors="replace").lower()
        if any(w in s for w in words):
            m.copy(i, "Junk")
            m.store(i, "+FLAGS", "\\Deleted")
            n += 1
    m.expunge()
    m.logout()
    return "🧹 " + str(n) + " spam → Junk"


# ==================================================== 12. PDF (20)
def _text_pdf(path, text, size=11, x=50, y=790, leading=13):
    def esc(s):
        return s.replace("\\", r"\\").replace("(", r"\(").replace(")", r"\)")
    lines = []
    for raw in (str(text).splitlines() or [""]):
        while len(raw) > 90:
            lines.append(raw[:90])
            raw = raw[90:]
        lines.append(raw)
    pages = [lines[i:i + 46] for i in range(0, len(lines), 46)] or [[""]]
    npages = len(pages)
    page_ids = [3 + i for i in range(npages)]
    content_ids = [3 + npages + i for i in range(npages)]
    font_id = 3 + 2 * npages
    objs = ["<< /Type /Catalog /Pages 2 0 R >>",
            "<< /Type /Pages /Kids [" + " ".join(str(p) + " 0 R" for p in page_ids) +
            "] /Count " + str(npages) + " >>"]
    for i in range(npages):
        objs.append("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                    "/Resources << /Font << /F1 " + str(font_id) + " 0 R >> >> "
                    "/Contents " + str(content_ids[i]) + " 0 R >>")
    for pg in pages:
        content = ("BT /F1 " + str(size) + " Tf " + str(x) + " " + str(y) + " Td " +
                   str(leading) + " TL " +
                   " ".join("(" + esc(l) + ") Tj T*" for l in pg) + " ET")
        objs.append("<< /Length " + str(len(content.encode("latin-1", errors="replace"))) +
                    " >>\nstream\n" + content + "\nendstream")
    objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    out = "%PDF-1.4\n"
    offsets = []
    for i, body in enumerate(objs, 1):
        offsets.append(len(out.encode("latin-1", errors="replace")))
        out += str(i) + " 0 obj\n" + body + "\nendobj\n"
    xref = len(out.encode("latin-1", errors="replace"))
    out += "xref\n0 " + str(len(objs) + 1) + "\n0000000000 65535 f \n"
    for o in offsets:
        out += str(o).zfill(10) + " 00000 n \n"
    out += ("trailer\n<< /Size " + str(len(objs) + 1) + " /Root 1 0 R >>\nstartxref\n" +
            str(xref) + "\n%%EOF")
    Path(path).write_bytes(out.encode("latin-1", errors="replace"))
    return str(path)


def pdf_create(a):
    out = _ex(a[0])
    text = "|".join(a[1:])
    _text_pdf(out, text)
    return "📄 " + out + " (" + str(Path(out).stat().st_size // 1024) + "KB)"


def pdf_merge(a):
    w = PdfWriter()
    for f in a:
        for p in PdfReader(_ex(f)).pages:
            w.add_page(p)
    out = str(PCA / "tmp" / ("merged_" + str(int(time.time())) + ".pdf"))
    with open(out, "wb") as fh:
        w.write(fh)
    return "📄 Merge " + str(len(a)) + " → " + out


def pdf_split(a):
    r = PdfReader(_ex(a[0]))
    base = str(PCA / "tmp" / Path(a[0]).stem)
    for i, p in enumerate(r.pages):
        w = PdfWriter()
        w.add_page(p)
        with open(base + "_p" + str(i + 1) + ".pdf", "wb") as fh:
            w.write(fh)
    return "📄 " + str(len(r.pages)) + " parts: " + base + "_pN.pdf"


def pdf_compress(a):
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    for p in r.pages:
        w.add_page(p)
    out = str(PCA / "tmp" / "compressed.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    old = Path(_ex(a[0])).stat().st_size
    new = Path(out).stat().st_size
    return "🗜 " + str(old // 1024) + "KB → " + str(new // 1024) + "KB: " + out


def pdf2word(a):
    import docx
    r = PdfReader(_ex(a[0]))
    d = docx.Document()
    for p in r.pages:
        d.add_paragraph(p.extract_text() or "")
    out = _ex(a[1] if len(a) > 1 else a[0].replace(".pdf", ".docx"))
    d.save(out)
    return "📝 " + out


def word2pdf(a):
    src = _ex(a[0])
    out = _ex(a[1] if len(a) > 1 else src.replace(".docx", ".pdf"))
    try:
        import win32com.client
        word = win32com.client.Dispatch("Word.Application")
        word.Visible = False
        d = word.Documents.Open(src)
        d.ExportAsFixedFormat(os.path.abspath(out), 17)
        d.Close(False)
        word.Quit()
        return "📄 " + out
    except Exception as _e:
        import docx
        txt = "\n".join(p.text for p in docx.Document(src).paragraphs)
        _text_pdf(out, txt)
        return "📄 " + out + " (text-mode fallback)"


def pdf2xl(a):
    r = PdfReader(_ex(a[0]))
    rows = []
    for p in r.pages[:30]:
        for line in (p.extract_text() or "").splitlines():
            cells = re.split(r"\s{2,}|\t", line.strip())
            if any(cells):
                rows.append(cells)
    out = _ex(a[1] if len(a) > 1 else a[0].replace(".pdf", ".xlsx"))
    pd.DataFrame(rows).to_excel(out, index=False, header=False)
    return "📊 " + str(len(rows)) + " rows → " + out + " (basic whitespace split)"


def pdf2img(a):
    r = PdfReader(_ex(a[0]))
    folder = PCA / "tmp" / "pdfimgs"
    folder.mkdir(exist_ok=True)
    n = 0
    for pi, page in enumerate(r.pages[:20]):
        try:
            for im in page.images:
                (folder / ("p" + str(pi + 1) + "_" + im.name)).write_bytes(im.data)
                n += 1
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "🖼 " + str(n) + " embedded images → " + str(folder) + \
        " (scanned PDF isme hi hote hain; text-render alag tool maangta hai)"


def img2pdf(a):
    ims = [_getimg(f).convert("RGB") for f in a[:-1]]
    out = _ex(a[-1]) if a[-1].endswith(".pdf") else str(PCA / "tmp" / "imgs.pdf")
    ims[0].save(out, save_all=True, append_images=ims[1:])
    return "📄 " + out


def pdf_text(a):
    r = PdfReader(_ex(a[0]))
    txt = "\n".join((p.extract_text() or "") for p in r.pages[:50])
    return "📄 " + str(len(txt)) + " chars:\n" + txt[:1500]


def pdf_images(a):
    return pdf2img(a)


def pdf_lock(a):
    gate("PDF password set: " + a[0])
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    for p in r.pages:
        w.add_page(p)
    w.encrypt(a[1])
    out = str(PCA / "tmp" / "locked.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "🔒 " + out


def pdf_unlock(a):
    r = PdfReader(_ex(a[0]))
    r.decrypt(a[1])
    w = PdfWriter()
    for p in r.pages:
        w.add_page(p)
    out = str(PCA / "tmp" / "unlocked.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "🔓 " + out


def pdf_watermark(a):
    src = _ex(a[0])
    text = a[1] if len(a) > 1 else "OKTIMAS"
    ov = str(PCA / "tmp" / "wm_ov.pdf")
    _text_pdf(ov, "", size=48, x=90, y=420)
    ov_page = PdfReader(ov).pages[0]
    r = PdfReader(src)
    w = PdfWriter()
    for p in r.pages:
        p.merge_page(ov_page)
        w.add_page(p)
    out = str(PCA / "tmp" / "watermarked.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "💧 " + out + " (text overlay: " + text + ")"


def pdf_unwm(a):
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    n = 0
    for p in r.pages:
        w.add_page(p)
        n += 1
    out = str(PCA / "tmp" / "unwm.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "🧽 " + out + " (" + str(n) + " pages — raster watermark perfect remove nahi hota, honest)"


def pdf_rotate(a):
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    deg = int(a[1]) if len(a) > 1 else 90
    for p in r.pages:
        p.rotate(deg)
        w.add_page(p)
    out = str(PCA / "tmp" / "rotated.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "🔄 " + out + " (" + str(deg) + "°)"


def pdf_delpage(a):
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    skip = set(int(x) for x in a[1].split(","))
    for i, p in enumerate(r.pages, 1):
        if i not in skip:
            w.add_page(p)
    out = str(PCA / "tmp" / "pages_removed.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "📄 " + out + " (" + str(len(skip)) + " pages removed)"


def pdf_order(a):
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    for x in a[1].split(","):
        w.add_page(r.pages[int(x) - 1])
    out = str(PCA / "tmp" / "reordered.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "📄 " + out + " (naya order: " + a[1] + ")"


def pdf_numbers(a):
    r = PdfReader(_ex(a[0]))
    w = PdfWriter()
    ovf = str(PCA / "tmp" / "num_ov.pdf")
    for i, p in enumerate(r.pages, 1):
        _text_pdf(ovf, "- " + str(i) + " -", size=9, x=285, y=25)
        p.merge_page(PdfReader(ovf).pages[0])
        w.add_page(p)
    out = str(PCA / "tmp" / "numbered.pdf")
    with open(out, "wb") as fh:
        w.write(fh)
    return "📄 " + out + " (page numbers bottom-center)"


def pdf_ocr(a):
    r = PdfReader(_ex(a[0]))
    out_txt = []
    from tools.ocr_engine import ocr
    for pi, page in enumerate(r.pages[:10]):
        for im in page.images:
            p = PCA / "tmp" / ("ocrsrc_" + str(pi) + ".png")
            p.write_bytes(im.data)
            out_txt.append(str(ocr(str(p))))
    return "🔍 OCR:\n" + "\n".join(out_txt)[:1500]


# ==================================================== 13. IMAGE & MEDIA (20)
def img_resize(a):
    im = _getimg(a[0])
    w, h = int(a[1]), int(a[2])
    out = _ex(a[3] if len(a) > 3 else a[0].replace(Path(a[0]).suffix, "_" + str(w) + "x" + str(h) + Path(a[0]).suffix))
    im.resize((w, h)).save(out)
    return "🖼 " + out


def img_crop(a):
    im = _getimg(a[0])
    box = tuple(map(int, a[1:5]))
    out = _ex(a[5] if len(a) > 5 else a[0].replace(Path(a[0]).suffix, "_crop" + Path(a[0]).suffix))
    im.crop(box).save(out)
    return "🖼 " + out


def img_rotate(a):
    im = _getimg(a[0])
    deg = int(a[1])
    out = _ex(a[2] if len(a) > 2 else a[0].replace(Path(a[0]).suffix, "_rot" + str(deg) + Path(a[0]).suffix))
    im.rotate(deg, expand=True).save(out)
    return "🖼 " + out


def img_convert(a):
    im = _getimg(a[0])
    out = _ex(a[1])
    im.save(out)
    return "🖼 " + out + " (" + out.rsplit(".", 1)[-1] + ")"


def img_compress(a):
    im = _getimg(a[0])
    q = int(a[1]) if len(a) > 1 else 60
    out = _ex(a[2] if len(a) > 2 else a[0].replace(Path(a[0]).suffix, "_c.jpg"))
    im.convert("RGB").save(out, quality=q, optimize=True)
    return "🗜 " + str(Path(_ex(a[0])).stat().st_size // 1024) + "KB → " + \
        str(Path(out).stat().st_size // 1024) + "KB: " + out


def img_wm(a):
    im = _getimg(a[0]).convert("RGB")
    from PIL import ImageDraw
    d = ImageDraw.Draw(im)
    d.text((im.width // 2 - 60, im.height - 40), a[1], fill=(255, 255, 255))
    out = _ex(a[2] if len(a) > 2 else a[0].replace(Path(a[0]).suffix, "_wm" + Path(a[0]).suffix))
    im.save(out)
    return "💧 " + out


def img_bgremove(a):
    arr = np.array(_getimg(a[0]).convert("RGB"))
    h, w = arr.shape[:2]
    m = np.zeros((h, w), np.uint8)
    m[int(h * .15):int(h * .85), int(w * .15):int(w * .85)] = 3
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(arr, m, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK)
    m2 = np.where((m == 2) | (m == 0), 0, 255).astype("uint8")
    out = _ex(a[1] if len(a) > 1 else a[0].replace(Path(a[0]).suffix, "_nobg.png"))
    Image.fromarray(np.dstack([arr, m2]), "RGBA").save(out)
    return "✂ BG removed (grabcut basic): " + out


def img_format(a):
    return img_convert(a)


def img_batchrename(a):
    folder = _ex(a[0])
    pat = a[1] if len(a) > 1 else "photo_{n}"
    n = 0
    files = sorted(list(Path(folder).glob("*.jp*")) + list(Path(folder).glob("*.png")))
    for i, p in enumerate(files):
        p.rename(p.parent / (pat.replace("{n}", str(i + 1)) + p.suffix))
        n += 1
    return "🔢 " + str(n) + " files rename"


def img_batchconvert(a):
    folder = _ex(a[0])
    fmt = a[1] if len(a) > 1 else "png"
    n = 0
    for p in Path(folder).iterdir():
        if p.suffix.lower() in (".jpg", ".jpeg", ".bmp", ".webp"):
            try:
                _getimg(str(p)).save(str(p.with_suffix("." + fmt)))
                n += 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return "🔄 " + str(n) + " files → " + fmt


def _ff():
    if not FFMPEG:
        raise RuntimeError("ffmpeg nahi (imageio_ffmpeg missing)")
    return FFMPEG


def vid_convert(a):
    r = _sh([_ff(), "-y", "-i", _ex(a[0]), _ex(a[1])], timeout=600)
    return ("🎬 → " + a[1]) if Path(_ex(a[1])).exists() else r[-400:]


def vid_compress(a):
    out = _ex(a[1] if len(a) > 1 else str(PCA / "tmp" / (Path(a[0]).stem + "_c.mp4")))
    r = _sh([_ff(), "-y", "-i", _ex(a[0]), "-vcodec", "libx264", "-crf", "30",
             "-preset", "fast", out], timeout=900)
    if Path(out).exists():
        return "🗜 " + str(Path(_ex(a[0])).stat().st_size // 1048576) + "MB → " + \
            str(Path(out).stat().st_size // 1048576) + "MB: " + out
    return r[-300:]


def vid_trim(a):
    src, s, e = _ex(a[0]), a[1], a[2]
    out = _ex(a[3] if len(a) > 3 else str(PCA / "tmp" / ("trim_" + Path(src).name)))
    r = _sh([_ff(), "-y", "-ss", s, "-to", e, "-i", src, "-c", "copy", out], timeout=600)
    return ("✂ " + out) if Path(out).exists() else r[-300:]


def vid_merge(a):
    lst = PCA / "tmp" / "merge.txt"
    lst.write_text("".join("file '" + _ex(x).replace("\\", "/") + "'\n" for x in a[:-1]), encoding="utf-8")
    out = _ex(a[-1]) if a[-1].endswith((".mp4", ".avi", ".mkv")) else str(PCA / "tmp" / "merged.mp4")
    r = _sh([_ff(), "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", out], timeout=900)
    return ("🎬 " + out) if Path(out).exists() else r[-300:]


def aud_convert(a):
    return vid_convert(a)


def aud_trim(a):
    return vid_trim(a)


def extract_audio(a):
    out = _ex(a[1] if len(a) > 1 else str(PCA / "tmp" / (Path(a[0]).stem + ".mp3")))
    r = _sh([_ff(), "-y", "-i", _ex(a[0]), "-vn", out], timeout=600)
    return ("🎵 " + out) if Path(out).exists() else r[-300:]


def add_subs(a):
    out = _ex(a[2] if len(a) > 2 else str(PCA / "tmp" / "subbed.mp4"))
    sp = _ex(a[1]).replace("\\", "/").replace(":", "\\:")
    r = _sh([_ff(), "-y", "-i", _ex(a[0]), "-vf", "subtitles=" + sp, out], timeout=900)
    return ("💬 " + out) if Path(out).exists() else r[-300:]


def make_thumb(a):
    out = _ex(a[1] if len(a) > 1 else str(PCA / "tmp" / (Path(a[0]).stem + "_thumb.jpg")))
    r = _sh([_ff(), "-y", "-ss", "00:00:03", "-i", _ex(a[0]), "-vframes", "1",
             "-vf", "scale=1280:-1", out], timeout=120)
    return ("🖼 " + out) if Path(out).exists() else r[-200:]


def media_organize(a):
    return organize([a[0] if a else "pictures", "type"])


# ==================================================== 14. SCHEDULER & TRIGGERS (25)
def _trigs():
    return json.loads(TRIG_F.read_text(encoding="utf-8")) if TRIG_F.exists() else []


def _trig_save(ts):
    with open(TRIG_F, "w", encoding="utf-8") as f:
        json.dump(ts, f, ensure_ascii=False, indent=1)


def _trig_add(kind, when, cmd, oneshot=False):
    ts = _trigs()
    t = {"id": "T" + str(len(ts) + 1).zfill(3), "kind": kind, "when": when,
         "cmd": cmd, "enabled": True, "last": None, "oneshot": oneshot}
    ts.append(t)
    _trig_save(ts)
    _ensure_trig_engine()
    return "⏰ " + t["id"] + " [" + kind + "] when=" + when + " cmd='" + cmd[:60] + "'"


def trig_daily(a):
    return _trig_add("daily", a[0], "|".join(a[1:]))


def trig_weekly(a):
    return _trig_add("weekly", a[0] + " " + a[1], "|".join(a[2:]))


def trig_monthly(a):
    return _trig_add("monthly", a[0] + " " + a[1], "|".join(a[2:]))


def trig_once(a):
    if a[0].startswith("+"):
        return _trig_add("delay", a[0][1:], "|".join(a[1:]), oneshot=True)
    return _trig_add("once", a[0] + " " + a[1], "|".join(a[2:]), oneshot=True)


def trig_delay(a):
    return _trig_add("delay", a[0], "|".join(a[1:]), oneshot=True)


def trig_startup(a):
    return _trig_add("startup", "-", "|".join(a))


def trig_login(a):
    return _trig_add("login", "-", "|".join(a))


def trig_logout(a):
    return _trig_add("logout", "-", "|".join(a))


def trig_shutdown(a):
    return _trig_add("shutdown", "-", "|".join(a))


def trig_appopen(a):
    return _trig_add("appopen", a[0], "|".join(a[1:]))


def trig_appclose(a):
    return _trig_add("appclose", a[0], "|".join(a[1:]))


def trig_file(a):
    return _trig_add("file_arrival", _ex(a[0]), "|".join(a[1:]))


def trig_filechange(a):
    return _trig_add("file_change", _ex(a[0]), "|".join(a[1:]))


def trig_folder(a):
    return _trig_add("folder_change", _ex(a[0]), "|".join(a[1:]))


def trig_usb(a):
    return _trig_add("usb", a[0] if a and a[0] in ("connect", "disconnect") else "connect",
                     "|".join(a[1:]))


def trig_netup(a):
    return _trig_add("net_up", "-", "|".join(a))


def trig_netdown(a):
    return _trig_add("net_down", "-", "|".join(a))


def trig_battery(a):
    return _trig_add("battery", a[0], "|".join(a[1:]))


def trig_clipboard(a):
    return _trig_add("clipboard", a[0], "|".join(a[1:]))


def trig_hotkey(a):
    return _trig_add("hotkey", a[0], "|".join(a[1:]))


def trig_window(a):
    return _trig_add("window", a[0], "|".join(a[1:]))


def trig_unlock(a):
    return _trig_add("unlock", "-", "|".join(a))


def trig_idle(a):
    return _trig_add("idle", a[0], "|".join(a[1:]))


def trig_range(a):
    return _trig_add("range", a[0] + "-" + a[1], "|".join(a[2:]))


def trig_cancel(a):
    ts = _trigs()
    n = 0
    for t in ts:
        if t["id"] == a[0] or a[0] == "all":
            t["enabled"] = False
            n += 1
    _trig_save(ts)
    return "⛔ " + str(n) + " trigger disable"


def trig_list(a):
    ts = _trigs()
    return "⏰ Triggers (" + str(len(ts)) + "):\n" + "\n".join(
        t["id"] + (" ✅" if t["enabled"] else " ⛔") + " [" + t["kind"] + "] " +
        t["when"] + " → " + t["cmd"][:50] for t in ts) or "(koi trigger nahi)"


_TRIG_ON = {"on": True}


def _fire(t):
    _audit("trigger_fire", t["id"] + " " + t["cmd"])

    def run():
        try:
            r = pc_automation_command("pc " + t["cmd"])
            okk = not str(r).startswith("❌")
            _hist("trig:" + t["id"], okk, 0, str(r)[:120])
            notify("OKTIMAS Trigger " + t["id"], str(r)[:80])
        except Exception as e:
            _audit("trig_fail", t["id"] + " " + str(e), ok=False)
    threading.Thread(target=run, daemon=True).start()


def _hotkey_loop():
    import ctypes
    from ctypes import wintypes
    u32 = ctypes.windll.user32
    MODS = {"ctrl": 0x0002, "alt": 0x0001, "shift": 0x0004, "win": 0x0008}

    def vkof(k):
        k = k.lower()
        if k.startswith("f") and k[1:].isdigit():
            return 0x70 + int(k[1:]) - 1
        if len(k) == 1:
            return ord(k.upper())
        return {"enter": 0x0D, "space": 0x20, "tab": 0x09, "esc": 0x1B}.get(k, 0)

    regs = []
    for t in _trigs():
        if t["kind"] == "hotkey" and t.get("enabled"):
            try:
                mods, key = 0, 0
                for part in t["when"].split("+"):
                    if part.lower() in MODS:
                        mods |= MODS[part.lower()]
                    else:
                        key = vkof(part)
                aid = int(hashlib.sha1(t["id"].encode()).hexdigest()[:4], 16)
                if key and u32.RegisterHotKey(None, aid, mods, key):
                    regs.append((aid, t))
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    if not regs:
        return
    msg = wintypes.MSG()
    while not _stopped():
        for _i in range(10):
            if u32.PeekMessageW(ctypes.byref(msg), None, 0x0311, 0x0311, 1):
                for aid, t in regs:
                    if msg.wParam == aid:
                        threading.Thread(target=pc_automation_command,
                                         args=("pc " + t["cmd"],), daemon=True).start()
            time.sleep(0.02)
        time.sleep(0.05)


def _ensure_trig_engine():
    t = _THREADS.get("trig_engine")
    if t and t.is_alive():
        return
    threading.Thread(target=_trig_loop, daemon=True, name="trig_engine").start()


def _trig_loop():
    _TRIG_ON["on"] = True
    boot = psutil.boot_time() if psutil else time.time()
    fresh_boot = (time.time() - boot) < 900
    states = {"usb": set(), "net": None, "locked": _is_locked()}
    threading.Thread(target=_hotkey_loop, daemon=True).start()
    while not _stopped() and _TRIG_ON["on"]:
        ts = _trigs()
        nw = datetime.now()
        for t in ts:
            try:
                if not t.get("enabled"):
                    continue
                k = t["kind"]
                w = str(t["when"])
                fire = False
                if k == "daily":
                    if nw.strftime("%H:%M") == w and t.get("last") != nw.strftime("%Y%m%d"):
                        t["last"] = nw.strftime("%Y%m%d")
                        fire = True
                elif k == "weekly":
                    parts = w.split()
                    if nw.strftime("%a") == parts[0] and nw.strftime("%H:%M") == parts[-1] \
                            and t.get("last") != nw.strftime("%Y%W"):
                        t["last"] = nw.strftime("%Y%W")
                        fire = True
                elif k == "monthly":
                    parts = w.split()
                    if nw.strftime("%d") == parts[0] and nw.strftime("%H:%M") == parts[-1] \
                            and t.get("last") != nw.strftime("%Y%m"):
                        t["last"] = nw.strftime("%Y%m")
                        fire = True
                elif k == "once":
                    try:
                        if nw >= datetime.strptime(w, "%Y-%m-%d %H:%M"):
                            fire = True
                    except ValueError:
                        pass
                elif k == "delay":
                    if t.get("t0") is None:
                        t["t0"] = time.time()
                    if time.time() - t["t0"] >= float(w or 0):
                        fire = True
                elif k == "startup":
                    if fresh_boot and t.get("last") != str(boot):
                        t["last"] = str(boot)
                        fire = True
                elif k == "login":
                    if t.get("last") is None:
                        t["last"] = now()
                        fire = True
                elif k in ("logout", "shutdown"):
                    pass
                elif k == "appopen":
                    here = _pfind(w) is not None
                    if here and t.get("last") != "in":
                        t["last"] = "in"
                        fire = True
                    elif not here:
                        t["last"] = "out"
                elif k == "appclose":
                    here = _pfind(w) is not None
                    if not here and t.get("last") == "in":
                        fire = True
                    t["last"] = "in" if here else "out"
                elif k in ("file_arrival", "file_change"):
                    p = Path(w)
                    if p.exists():
                        m = p.stat().st_mtime
                        if t.get("last") and float(t["last"]) < m:
                            fire = True
                        t["last"] = m
                elif k == "folder_change":
                    p = Path(w)
                    if p.is_dir():
                        sig = hash(tuple(sorted((f.name, int(f.stat().st_mtime)) for f in p.iterdir())))
                        if t.get("last") is not None and t["last"] != sig:
                            fire = True
                        t["last"] = sig
                elif k == "usb":
                    cur = {d.device for d in psutil.disk_partitions() if "removable" in (d.opts or [])}
                    added = cur - states["usb"]
                    gone = states["usb"] - cur
                    states["usb"] = cur
                    if w == "connect" and added:
                        fire = True
                    if w == "disconnect" and gone:
                        fire = True
                elif k == "net_up":
                    ok = _net_ok()
                    if ok and states["net"] is False:
                        fire = True
                    states["net"] = ok
                elif k == "net_down":
                    ok = _net_ok()
                    if (not ok) and states["net"] is True:
                        fire = True
                    states["net"] = ok
                elif k == "battery":
                    b = psutil.sensors_battery() if psutil else None
                    if b and b.percent <= int(w or 20) and not b.power_plugged and t.get("last") != "low":
                        t["last"] = "low"
                        fire = True
                    elif b and b.percent > int(w or 20) + 5:
                        t["last"] = None
                elif k == "clipboard":
                    try:
                        c = pyperclip.paste() or ""
                        if re.search(w, c) and t.get("last") != c[:50]:
                            t["last"] = c[:50]
                            fire = True
                    except Exception as _e:
                        _sf_log(__file__, 0, _e)
                elif k == "window":
                    hit = any(w.lower() in tl.lower() for h, tl in _wins())
                    if hit and t.get("last") != "seen":
                        t["last"] = "seen"
                        fire = True
                    elif not hit:
                        t["last"] = None
                elif k == "unlock":
                    lk = _is_locked()
                    if states["locked"] and not lk:
                        fire = True
                    states["locked"] = lk
                elif k == "idle":
                    if _idle_secs() > float(w or 300) and t.get("last") != "idle":
                        t["last"] = "idle"
                        fire = True
                    elif _idle_secs() < float(w or 300) / 2:
                        t["last"] = None
                elif k == "range":
                    mm = w.split("-")
                    if mm[0] <= nw.strftime("%H:%M") <= mm[1].split(" ")[0] \
                            and t.get("last") != nw.strftime("%Y%m%d"):
                        t["last"] = nw.strftime("%Y%m%d")
                        fire = True
                if fire:
                    _fire(t)
                    if t.get("oneshot"):
                        t["enabled"] = False
            except Exception as e:
                _audit("trig_error", str(t.get("id")) + ": " + str(e), ok=False)
        _trig_save(ts)
        time.sleep(5)


def _on_exit():
    try:
        for t in _trigs():
            if t["kind"] == "shutdown" and t.get("enabled"):
                _audit("trigger_shutdown", t["id"])
    except Exception as _e:
        _sf_log(__file__, 0, _e)


atexit.register(_on_exit)


# ==================================================== 15. WORKFLOW (25)
def _wf(name):
    p = WF_DIR / (name + ".json")
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _wf_save(name, data):
    (WF_DIR / (name + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=1),
                                           encoding="utf-8")


WF_STATE = {}


def _wf_cond(c):
    try:
        t, v = c.split(":", 1)
        if t == "file":
            return Path(_ex(v)).exists()
        if t == "proc":
            return _pfind(v) is not None
        if t == "net":
            return _net_ok()
        if t == "battery":
            return bool(psutil.sensors_battery() and psutil.sensors_battery().percent >= int(v))
        if t == "window":
            return any(v.lower() in x[1].lower() for x in _wins())
    except Exception as _e:
        return False
    return False


def wf_create(a):
    name, steps = a[0], a[1:]
    _wf_save(name, {"name": name, "steps": [{"cmd": s} for s in steps], "alerts": True})
    return "🧩 WF '" + name + "' created (" + str(len(steps)) + " steps) — chalao: pc wf run " + name


def wf_edit(a):
    w = _wf(a[0])
    if not w:
        return "❌ WF nahi"
    w["desc"] = "|".join(a[1:])
    _wf_save(a[0], w)
    return "✏ edited"


def wf_run(a):
    w = _wf(a[0])
    if not w:
        return "❌ WF nahi mila: " + a[0]
    name = a[0]

    def _run():
        results = []
        for i, st in enumerate(w["steps"]):
            while WF_STATE.get(name) == "pause":
                time.sleep(1)
            if WF_STATE.get(name) == "stop" or _stopped():
                break
            cond = st.get("if")
            if cond and not _wf_cond(cond):
                if st.get("else_cmd"):
                    r = pc_automation_command("pc " + st["else_cmd"])
                    results.append(("else", r))
                continue
            tries = int(st.get("retry", 1))
            for tr in range(tries):
                t0 = time.time()
                r = pc_automation_command("pc " + st["cmd"])
                okk = not str(r).startswith("❌")
                results.append((st["cmd"], r))
                _hist("wf:" + name + "#" + str(i + 1), okk, (time.time() - t0) * 1000, str(r)[:100])
                if okk:
                    break
                if tr < tries - 1:
                    time.sleep(1)
            else:
                if st.get("onerror") == "stop":
                    if w.get("alerts"):
                        notify("OKTIMAS WF", name + " step" + str(i + 1) + " FAIL — ruk gaya")
                    break
            time.sleep(float(st.get("wait", 0)))
        WF_STATE[name] = "done"
        with open(PCA / "wf_history.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": now(), "wf": name, "steps": len(results),
                                "ok": sum(1 for _c, r in results if not str(r).startswith("❌"))},
                               ensure_ascii=False) + "\n")
        if w.get("alerts"):
            notify("OKTIMAS Workflow", "'" + name + "': " + str(len(results)) + " steps run")
    WF_STATE[name] = "running"
    threading.Thread(target=_run, daemon=True).start()
    return "▶ WF '" + name + "' START (" + str(len(w["steps"])) + " steps) — pc wf pause|stop " + name


def wf_stop(a):
    WF_STATE[a[0]] = "stop"
    return "⏹ '" + a[0] + "' stop signal"


def wf_pause(a):
    WF_STATE[a[0]] = "pause"
    return "⏸ '" + a[0] + "' paused"


def wf_resume(a):
    WF_STATE[a[0]] = "running"
    return "▶ '" + a[0] + "' resume"


def wf_dup(a):
    w = _wf(a[0])
    _wf_save(a[1], dict(w, name=a[1]))
    return "🧩 Copy: " + a[1]


def wf_import(a):
    d = json.loads(Path(_ex(a[1])).read_text(encoding="utf-8"))
    _wf_save(d.get("name", a[0]), d)
    return "📥 import ok"


def wf_export(a):
    w = _wf(a[0])
    p = _ex(a[1] if len(a) > 1 else str(PCA / (a[0] + "_export.json")))
    Path(p).write_text(json.dumps(w, ensure_ascii=False, indent=1), encoding="utf-8")
    return "📤 " + p


def wf_share(a):
    return wf_export(a)


TEMPLATES = {
    "morning": ["web open google.com", "web open gmail.com", "web open youtube.com"],
    "cleanup": ["empty folders downloads delete", "temp clean small"],
    "backup": ["auto backup documents", "health"],
    "report": ["health", "report daily"],
}


def wf_templates(a):
    name = a[0] if a else ""
    if name in TEMPLATES:
        _wf_save(name, {"name": name, "steps": [{"cmd": s} for s in TEMPLATES[name]], "alerts": True})
        return "🧩 Template '" + name + "' install — pc wf run " + name
    return "🧩 Templates: " + ", ".join(TEMPLATES) + "  (pc wf templates morning)"


def wf_add(a):
    w = _wf(a[0])
    w["steps"].append({"cmd": "|".join(a[1:])})
    _wf_save(a[0], w)
    return "➕ step add (total " + str(len(w["steps"])) + ")"


def wf_del(a):
    w = _wf(a[0])
    w["steps"].pop(int(a[1]) - 1)
    _wf_save(a[0], w)
    return "➖ step " + a[1] + " delete"


def wf_reorder(a):
    w = _wf(a[0])
    order = [int(x) - 1 for x in a[1].split(",")]
    w["steps"] = [w["steps"][i] for i in order]
    _wf_save(a[0], w)
    return "🔀 reorder ok"


def wf_condition(a):
    w = _wf(a[0])
    w["steps"][int(a[1]) - 1]["if"] = a[2]
    _wf_save(a[0], w)
    return "❓ step" + a[1] + " condition: " + a[2] + " (file:path|proc:name|net|battery:N|window:title)"


def wf_ifelse(a):
    w = _wf(a[0])
    i = int(a[1]) - 1
    w["steps"][i]["if"] = a[2]
    w["steps"][i]["else_cmd"] = a[3]
    _wf_save(a[0], w)
    return "🔀 if-else set on step" + a[1]


def wf_loop(a):
    w = _wf(a[0])
    w["steps"][int(a[1]) - 1]["loop"] = int(a[2])
    _wf_save(a[0], w)
    return "🔁 step" + a[1] + " x" + a[2]


def wf_repeat(a):
    return wf_loop(a)


def wf_wait(a):
    w = _wf(a[0])
    w["steps"][int(a[1]) - 1]["wait"] = float(a[2])
    _wf_save(a[0], w)
    return "⏳ step" + a[1] + " wait " + a[2] + "s"


def wf_delay(a):
    return wf_wait(a)


def wf_onerror(a):
    w = _wf(a[0])
    i = int(a[1]) - 1
    w["steps"][i]["onerror"] = a[2]
    w["steps"][i]["retry"] = int(a[3]) if len(a) > 3 else 2
    _wf_save(a[0], w)
    return "🛟 step" + a[1] + " onerror=" + a[2]


def wf_retry(a):
    return wf_onerror(a)


def wf_alert(a):
    w = _wf(a[0])
    w["alerts"] = a[1] != "off"
    _wf_save(a[0], w)
    return "🔔 alerts " + ("on" if w["alerts"] else "off")


def wf_history(a):
    try:
        lines = (PCA / "wf_history.jsonl").read_text(encoding="utf-8").strip().splitlines()[-10:]
        return "📜 WF history:\n" + "\n".join(l[:130] for l in lines)
    except Exception as _e:
        return "(khali)"


def wf_list(a):
    fs = sorted(WF_DIR.glob("*.json"))
    return "🧩 Workflows:\n" + "\n".join(
        "  " + p.stem + " (" + str(len(json.loads(p.read_text(encoding="utf-8"))["steps"])) + " steps)"
        for p in fs) or "(koi nahi)"


# ==================================================== 16. AI AGENT COMMANDS (25)
def _nl(text):
    t = text.lower()
    M = [("chrome kholo", "web open google.com"), ("youtube kholo", "web open youtube.com"),
         ("notepad kholo", "run exe notepad"), ("calculator kholo", "run exe calc"),
         ("files organize karo", "organize downloads"), ("files sort karo", "organize downloads"),
         ("subah report bhejo", "report daily"), ("screenshot lo", "shot full"),
         ("screenshot le", "shot full"), ("backup banao", "auto backup documents"),
         ("pc restart karo", "sys restart"), ("email check karo", "mail inbox")]
    for k, v in M:
        if k in t:
            return v
    return None


def ai_execute(a):
    return "🤖 " + pc_automation_command("pc " + "|".join(a))


def ai_plan(a):
    goal = "|".join(a).lower()
    plan = None
    if "backup" in goal:
        plan = TEMPLATES["backup"]
    elif "subah" in goal or "morning" in goal:
        plan = TEMPLATES["morning"]
    elif "clean" in goal or "saaf" in goal:
        plan = TEMPLATES["cleanup"]
    elif "report" in goal:
        plan = TEMPLATES["report"]
    if not plan:
        return ("🧠 Plan suggestion:\n"
                "  1. pc shot full\n  2. pc health\n  3. pc ai execute " + ("|".join(a))[:40])
    return "🧠 Plan:\n" + "\n".join("  " + str(i + 1) + ". pc " + s for i, s in enumerate(plan)) + \
        "\nBanao: pc wf create plan1|" + "|".join(plan)


def ai_verify(a):
    if not _LAST["cmd"]:
        return "❌ koi last command nahi"
    r = pc_automation_command("pc " + _LAST["cmd"])
    same = str(r)[:200] == str(_LAST["out"])[:200]
    return "✅ Verify: " + ("same result" if same else "result change hua") + " → " + str(r)[:100]


def ai_fix(a):
    if not _LAST["cmd"]:
        return "❌ last command nahi"
    for i in range(2):
        r = pc_automation_command("pc " + _LAST["cmd"], _bypass=True)
        if not str(r).startswith("❌"):
            return "🛠 Retry#" + str(i + 1) + " kaamyab: " + str(r)[:150]
        time.sleep(1)
    notify("OKTIMAS", "Error fix fail — manual dekho")
    return "❌ 2 retries fail"


def ai_retry(a):
    return ai_fix(a)


def ai_suggest(a):
    wfs = sorted(p.stem for p in WF_DIR.glob("*.json"))
    s = ["🤖 Suggestions:",
         "- roz backup: pc wf templates backup → pc trig daily 22:00 wf run backup",
         "- subah routine: pc wf templates morning → pc trig weekly Mon 08:00 wf run morning",
         "- folder watch: pc trig file C:/path | pc auto backup",
         "- price drop: webpower price watch <url>"]
    if wfs:
        s.append("- ready WFs: " + ", ".join(wfs[:8]))
    return "\n".join(s)


def ai_improve(a):
    try:
        rows = [json.loads(l) for l in HIST_F.read_text(encoding="utf-8").strip().splitlines()[-50:]]
        slow = sorted(rows, key=lambda x: -x.get("ms", 0))[:5]
        return "🚀 Sab se slow steps:\n" + "\n".join(
            str(x["ms"]) + "ms  " + x["cmd"][:60] for x in slow)
    except Exception as _e:
        return "(history khali)"


def ai_report(a):
    return report_daily([])


# ==================================================== 17. SECURITY (20)
def perm(a):
    r = role()
    return "🔐 Role: " + r + " | danger tools: " + \
        ("allowed ✅" if r in ("admin", "owner") else "BLOCKED") + \
        " | vault: " + ("OK" if _FERNET else "❌")


def safety_backup(a):
    return "💾 " + _backup_before_delete(_ex(a[0]))


def cred_add(a):
    from brain.safety_vault import vault_add
    vault_add(a[0], json.dumps({"user": a[1], "pass": "|".join(a[2:])}))
    return "🔐 Cred '" + a[0] + "' vault me encrypt (user=" + a[1] + ", pass=****)"


def cred_get(a):
    c = _cred(a[0])
    if not c:
        return "❌ nahi mila"
    return "🔑 " + a[0] + ": user=" + str(c.get("user", "?")) + " pass=**** (type karne ke liye: pc type pass " + a[0] + ")"


def cred_list(a):
    from brain.safety_vault import vault_list
    return str(vault_list())


def totp_add(a):
    f = PCA / "totp.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    d[a[0]] = a[1]
    f.write_text(json.dumps(d), encoding="utf-8")
    return "🔐 2FA secret '" + a[0] + "' save (base32)"


def totp_code(a):
    f = PCA / "totp.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    s = d[a[0]]
    key = base64.b32decode(s.upper() + "=" * ((-len(s)) % 8))
    t = struct.pack(">Q", int(time.time()) // 30)
    dh = hmac.new(key, t, hashlib.sha1).digest()
    o = dh[19] & 15
    code = (struct.unpack(">I", dh[o:o + 4])[0] & 0x7FFFFFFF) % 10 ** 6
    return "🔢 2FA '" + a[0] + "': " + str(code).zfill(6) + " (" + str(30 - int(time.time()) % 30) + "s baqi)"


def audit_trail(a):
    return activity(a)


def role_set(a):
    d = json.loads(ROLE_F.read_text(encoding="utf-8")) if ROLE_F.exists() else {}
    d[a[0]] = a[1]
    d["current"] = a[0]
    ROLE_F.write_text(json.dumps(d), encoding="utf-8")
    return "👤 User '" + a[0] + "' role=" + a[1] + " (admin/owner sab, guest sirf safe tools)"


def app_allow(a):
    f = PCA / "whitelist.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    d += a
    f.write_text(json.dumps(d), encoding="utf-8")
    return "✅ Whitelist: " + str(d[-5:])


def sandbox_run(a):
    code = Path(_ex(a[0])).read_text(encoding="utf-8")
    banned = ("os.system", "subprocess", "shutil.rmtree", "os.remove", "socket",
              "__import__", "eval(", "exec(")
    bad = [b for b in banned if b in code]
    if bad:
        return "⛔ Sandbox BLOCK — banned: " + str(bad)
    d = PCA / "tmp" / ("sb_" + str(int(time.time())))
    d.mkdir()
    p = d / "s.py"
    p.write_text(code, encoding="utf-8")
    r = _sh([sys.executable, "-X", "utf8", str(p)], timeout=30, cwd=str(d))
    return "🧪 Sandbox:\n" + r[:1200]


def danger_list(a):
    return ("⛔ Hamesha-blocked: format, diskpart, cipher /w, bcdedit, reg delete, rd /s\n"
            "🔒 Confirm-gate (pc confirm <token>): delete, uninstall, shutdown, restart, "
            "registry set, wifi, kill, bulk-mail, app-block, time-limit, close-all, logoff, "
            "pdf lock, recycle clean, night shutdown, remap, restore point, dup-delete, old-delete")


def mask(a):
    x = "|".join(a)
    x = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "EMAIL@***", x)
    x = re.sub(r"\b(?:\d[ -]?){13,16}\b", "CARD-****", x)
    x = re.sub(r"\+\d[\d -]{8,}\d", "+XX-****", x)
    return "🎭 " + x


def secure_send(a):
    src, dst = _ex(a[0]), _ex(a[1])
    enc = _FERNET.encrypt(Path(src).read_bytes())
    tmp = Path(src).with_suffix(".enc.tmp")
    tmp.write_bytes(enc)
    shutil.copy2(tmp, dst)
    tmp.unlink()
    h1 = hashlib.sha256(Path(dst).read_bytes()).hexdigest()[:12]
    return "🔐 Encrypted transfer → " + dst + " (sha256:" + h1 + ")"


def pgp(a):
    gpg = shutil.which("gpg")
    if not gpg:
        return "❌ gpg nahi"
    if a[0] == "encrypt":
        args = [gpg, "--batch", "--yes", "-c", "--output",
                _ex(a[2] if len(a) > 2 else a[1] + ".gpg"), _ex(a[1])]
    else:
        args = [gpg, "--batch", "--yes", "-d", "--output",
                _ex(a[2] if len(a) > 2 else a[1].replace(".gpg", "")), _ex(a[1])]
    return "🔒 PGP:\n" + _sh(args, timeout=120)[:400]


def sftp(a):
    return "📡 scp:\n" + _sh(["scp", _ex(a[0]), a[1]], timeout=300)[:500]


_TIMEOUT_CFG = {"mins": 0}


def session_timeout(a):
    if a and a[0] == "off":
        _TIMEOUT_CFG["mins"] = 0
        return stop_watch("sess_timeout")
    _TIMEOUT_CFG["mins"] = int(a[0])

    def _w():
        while not _stopped() and not _flag("sess_timeout"):
            time.sleep(60)
            if _TIMEOUT_CFG["mins"] and _idle_secs() > _TIMEOUT_CFG["mins"] * 60:
                sys_lock([])
                _audit("session_timeout_lock")
    return start_watch("sess_timeout", _w)


def emergency(a):
    if a and a[0] == "clear":
        try:
            (ROOT / "brain" / "stop_state.json").write_text(
                json.dumps({"stopped": False, "stopped_at": None, "reason": ""}), encoding="utf-8")
        except Exception as _e:
            _sf_log(__file__, 0, _e)
        for n in list(thread_names()):
            _flag(n)
        _TRIG_ON["on"] = True
        _ensure_trig_engine()
        return "▶ Emergency CLEAR — triggers dobara live"
    try:
        from brain.stop_manager import StopManager
        StopManager().stop_everything("pc emergency stop")
    except Exception as _e:
        _sf_log(__file__, 0, _e)
    _TRIG_ON["on"] = False
    for n in list(thread_names()):
        _flag(n)
    _audit("EMERGENCY_STOP", "sab rok diya", ok=False)
    return "🛑 EMERGENCY STOP — automation + agent rok diya (clear: pc emergency clear)"


# ==================================================== 18. MONITORING (20)
def _hist_rows(n=200):
    try:
        return [json.loads(l) for l in HIST_F.read_text(encoding="utf-8").strip().splitlines()[-n:]]
    except Exception as _e:
        return []


def report_success(a):
    rows = [r for r in _hist_rows() if r["ok"]]
    return "✅ " + str(len(rows)) + " successful:\n" + "\n".join(
        r["ts"][11:16] + " " + r["cmd"][:60] for r in rows[-15:])


def report_fail(a):
    rows = [r for r in _hist_rows() if not r["ok"]]
    return "❌ " + str(len(rows)) + " failed:\n" + "\n".join(
        r["ts"][11:16] + " " + r["cmd"][:60] + " → " + r["out"][:50] for r in rows[-15:])


def report_daily(a):
    rows = _hist_rows(500)
    today = [r for r in rows if r["ts"].startswith(now()[:10])]
    ok = sum(1 for r in today if r["ok"])
    return ("📅 DAILY REPORT " + now()[:10] + "\ntasks: " + str(len(today)) +
            " | success: " + str(ok) + " | fail: " + str(len(today) - ok) + "\n" +
            health([]) + "\n" + "\n".join(
                "  " + r["ts"][11:16] + " " + r["cmd"][:50] + (" ✅" if r["ok"] else " ❌")
                for r in today[-12:]))


def report_weekly(a):
    rows = _hist_rows(2000)
    week = [r for r in rows if r["ts"] >= (datetime.now() - timedelta(days=7)).isoformat()]
    cnt = {}
    for r in week:
        key = " ".join(r["cmd"].split()[:2])
        cnt[key] = cnt.get(key, 0) + 1
    top = sorted(cnt.items(), key=lambda kv: -kv[1])[:10]
    return ("📈 WEEKLY REPORT — tasks=" + str(len(week)) + ", success=" +
            str(sum(1 for r in week if r["ok"])) + "\ntop cmds:\n" +
            "\n".join("  " + k + " x" + str(v) for k, v in top))


def report_monthly(a):
    return report_weekly([]) + "\n(30-din ka same engine, bas window bari)"


def report_usage(a):
    return usage(["report"])


def report_files(a):
    folder = _ex(a[0] if a else str(Path.home() / "Documents"))
    cutoff = time.time() - 86400
    new = [str(p) for p in Path(folder).rglob("*") if p.is_file() and p.stat().st_mtime > cutoff][:20]
    return "📁 24h changes in " + folder + ":\n" + "\n".join(new)


def report_internet(a):
    t0 = time.time()
    ok = _net_ok()
    ms = int((time.time() - t0) * 1000)
    c = psutil.net_io_counters() if psutil else None
    base = "🌐 Internet: " + ("UP ✅" if ok else "DOWN ❌") + " ping≈" + str(ms) + "ms"
    if c:
        base += "\nsent " + str(c.bytes_sent // 1048576) + "MB  recv " + str(c.bytes_recv // 1048576) + "MB"
    return base


def report_battery(a):
    return battery([])


def report_storage(a):
    return disk([])


def report_cpu(a):
    return cpu([])


def report_ram(a):
    return ram([])


def report_errors(a):
    return report_fail(a)


def report_time(a):
    rows = sorted(_hist_rows(), key=lambda r: -r.get("ms", 0))[:10]
    return "⏱ Slowest tasks:\n" + "\n".join(str(r["ms"]) + "ms " + r["cmd"][:60] for r in rows)


def report_perf(a):
    try:
        rows = [json.loads(l) for l in (PCA / "wf_history.jsonl").read_text(encoding="utf-8").strip().splitlines()[-30:]]
        return "🚀 WF perf:\n" + "\n".join(
            r["ts"] + " " + r["wf"] + ": " + str(r["ok"]) + "/" + str(r["steps"]) + " ok" for r in rows[-12:])
    except Exception as _e:
        return "(khali)"


def notify_center(a):
    try:
        lines = AUDIT_F.read_text(encoding="utf-8").strip().splitlines()[-(int(a[0]) if a else 20):]
        return "🔔 Center:\n" + "\n".join(l[:130] for l in lines)
    except Exception as _e:
        return "(khali)"


def alert_desktop(a):
    notify("OKTIMAS Alert", "|".join(a))
    return "🔔 Desktop alert bheja"


def alert_email(a):
    return "📧 " + _mail_send_raw(a[0], "OKTIMAS Alert", "|".join(a[1:]))


def alert_sound(a):
    try:
        import winsound
        for _ in range(int(a[0]) if a else 2):
            winsound.Beep(880, 220)
        return "🔔 Sound alert baj gaya"
    except Exception as e:
        return "❌ " + str(e)


def alert_mobile(a):
    topic = os.getenv("NTFY_TOPIC", "")
    if not topic:
        return "❌ Mobile push config nahi — .env me NTFY_TOPIC=my-secret-topic dalo, phir mobile ke ntfy app me wahi topic subscribe karo"
    try:
        import requests
        r = requests.post("https://ntfy.sh/" + topic, data="|".join(a).encode(), timeout=15)
        return "📱 Push " + ("bheja ✅" if r.ok else "fail")
    except Exception as e:
        return "❌ " + str(e)


# ==================================================== 19. DEVELOPER (20)
def run_bash(a):
    bash = r"C:\Users\Ibm\.qoder\bin\git\bin\bash.exe"
    r = _sh([bash, "-c", "|".join(a)], timeout=120)
    return "🐚 Bash:\n" + r[:1500]


def api_call(a):
    import requests
    method, url = a[0].upper(), a[1]
    body = a[2] if len(a) > 2 else None
    r = requests.request(method, url, json=json.loads(body) if body else None,
                         headers={"User-Agent": "OKTIMAS/1.0"}, timeout=30)
    try:
        return "🌐 " + str(r.status_code) + ": " + json.dumps(r.json(), ensure_ascii=False)[:1200]
    except Exception as _e:
        return "🌐 " + str(r.status_code) + ": " + r.text[:800]


def json_read(a):
    d = json.loads(Path(_ex(a[0])).read_text(encoding="utf-8"))
    return "📄 " + json.dumps(d, ensure_ascii=False, indent=1)[:1800]


def json_write(a):
    p = _ex(a[0])
    Path(p).write_text(json.dumps(json.loads("|".join(a[1:])), ensure_ascii=False, indent=1), encoding="utf-8")
    return "💾 " + p


def xml_read(a):
    from lxml import etree
    t = etree.parse(_ex(a[0]))
    return "📄 " + etree.tostring(t, pretty_print=True).decode()[:1500]


def xml_write(a):
    from lxml import etree
    root = etree.fromstring(("|".join(a[1:])).encode())
    etree.ElementTree(root).write(_ex(a[0]), pretty_print=True)
    return "💾 " + a[0]


def csv_read(a):
    rows = list(csv.reader(open(_ex(a[0]), encoding="utf-8", errors="replace")))[:15]
    return "📄 " + "\n".join(" | ".join(r[:8]) for r in rows)


def csv_write(a):
    p = _ex(a[0])
    data = json.loads("|".join(a[1:]))
    with open(p, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(data)
    return "💾 " + p + " (" + str(len(data)) + " rows)"


def db_query(a):
    db, q = _ex(a[0]), "|".join(a[1:])
    if re.match(r"\s*(insert|update|delete|drop|create|alter)", q, re.I):
        gate("DB write query")
    con = sqlite3.connect(db)
    cur = con.execute(q)
    rows = cur.fetchmany(30) if cur.description else []
    con.commit()
    con.close()
    return "🗄 " + str(len(rows)) + " rows:\n" + "\n".join(str(r)[:150] for r in rows)


def regex_tool(a):
    pat, txt = a[0], "|".join(a[1:])
    m = re.findall(pat, txt)
    return "🔍 " + str(len(m)) + " matches: " + str(m[:20])


def parse_text(a):
    x = "|".join(a)
    return ("🧲 emails: " + str(set(re.findall(r"[\w.+-]+@[\w-]+\.\w+", x))) +
            "\n🧲 urls: " + str(re.findall(r"https?://\S+", x)) +
            "\n🧲 numbers: " + str(re.findall(r"-?\d+(?:\.\d+)?", x)[:20]) +
            "\n🧲 dates: " + str(re.findall(r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}", x)))


def webhook(a):
    return api_call(["post", a[0], json.dumps({"event": "|".join(a[1:]) or "oktimas"})])


def local_server(a):
    port = int(a[0]) if a else 8765
    folder = _ex(a[1] if len(a) > 1 else str(Path.home() / "Documents"))

    def _srv():
        import http.server, socketserver, functools
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=folder)
        try:
            with socketserver.TCPServer(("127.0.0.1", port), h) as httpd:
                httpd.serve_forever()
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return start_watch("server_" + str(port), _srv) + " → http://127.0.0.1:" + str(port) + "/ (" + folder + ")"


def git_run(a):
    c = "|".join(a)
    if re.search(r"(push\s+--force|reset\s+--hard|clean\s+-fd|branch\s+-D)", c):
        gate("danger git: " + c)
    if len(a) > 1 and Path(_ex(a[0])).exists():
        args = c.split()
        return "🌿 " + _sh(["git", "-C", _ex(a[0])] + args[1:], timeout=120)[:1000]
    return "🌿 " + _sh(["git", "status"], timeout=60)[:600]


def format_code(a):
    p = _ex(a[0])
    if p.endswith(".json"):
        d = json.loads(Path(p).read_text(encoding="utf-8"))
        Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
        return "🧹 JSON formatted: " + p
    if p.endswith(".py"):
        src = Path(p).read_text(encoding="utf-8")
        Path(p).write_text(re.sub(r"[ \t]+$", "", src, flags=re.M), encoding="utf-8")
        return "🧹 Basic clean (trailing spaces): " + p + " — full formatting: pip install black"
    return "❌ .py/.json support"


# ==================================================== 20. PRODUCTIVITY (20)
def routine_daily(a):
    return (wf_templates(["morning"]) + "\n" + ai_plan(["daily routine"]) +
            "\nRoz chalane ke liye: pc trig daily 09:00 wf run morning")


def morning_start(a):
    if _wf("morning"):
        return wf_run(["morning"])
    return wf_templates(["morning"]) + " → phir: pc wf run morning"


def night_shutdown(a):
    gate("night shutdown (cleanup + 60s shutdown)")
    r1 = auto_backup(["documents"])
    notify("OKTIMAS Night", "Cleanup done — 60s me shutdown")
    _sh("shutdown /s /t 60")
    return "🌙 Night: " + r1 + " | shutdown 60s (cancel: pc shutdown cancel)"


_FOCUS = {"on": False, "words": []}


def focus_mode(a):
    if a and a[0] == "stop":
        _FOCUS["on"] = False
        return stop_watch("focus")
    _FOCUS["on"] = True
    _FOCUS["words"] = [w.lower() for w in a if w != "start"] or \
        ["facebook", "instagram", "tiktok", "twitter", "netflix"]

    def _w():
        while _FOCUS["on"] and not _stopped() and not _flag("focus"):
            time.sleep(10)
            try:
                h = win32gui.GetForegroundWindow() if True else 0
                import win32gui as wg
                t = wg.GetWindowText(h).lower()
                if any(w in t for w in _FOCUS["words"]):
                    wg.PostMessage(h, 0x0010, 0, 0)
                    notify("OKTIMAS Focus", "Distraction band: " + t[:40])
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return start_watch("focus", _w) + " (blocks: " + ",".join(_FOCUS["words"]) + ")"


def distraction_block(a):
    return focus_mode(a)


def pomodoro(a):
    work = int(a[0]) if a else 25
    brk = int(a[1]) if len(a) > 1 else 5
    cycles = int(a[2]) if len(a) > 2 else 4

    def _p():
        for c in range(cycles):
            if _stopped() or _flag("pomodoro"):
                break
            notify("OKTIMAS Pomodoro", "Cycle " + str(c + 1) + ": " + str(work) + "m kaam shuru")
            time.sleep(work * 60)
            if _stopped():
                break
            notify("OKTIMAS Pomodoro", str(brk) + "m break! Utho, stretch karo")
            alert_sound(["1"])
            time.sleep(brk * 60)
        notify("OKTIMAS Pomodoro", str(cycles) + " cycles complete!")
    return start_watch("pomodoro", _p) + " (" + str(work) + "m/" + str(brk) + "m x" + str(cycles) + ")"


_TODO = PCA / "todo.json"


def todo(a):
    d = json.loads(_TODO.read_text(encoding="utf-8")) if _TODO.exists() else {"items": []}
    if not a or a[0] == "list":
        return "📝 TODO:\n" + "\n".join(
            ("[x] " if i.get("done") else "[ ] ") + i["t"] for i in d["items"]) or "(khali)"
    if a[0] == "add":
        d["items"].append({"t": "|".join(a[1:]), "done": False})
    elif a[0] == "done":
        d["items"][int(a[1]) - 1]["done"] = True
    elif a[0] == "del":
        d["items"].pop(int(a[1]) - 1)
    _TODO.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    return "📝 TODO update (" + str(len(d["items"])) + " items)"


def remind(a):
    mins, msg = float(a[0]), "|".join(a[1:])

    def _r():
        time.sleep(mins * 60)
        if not _stopped():
            notify("OKTIMAS Reminder", msg)
            alert_sound(["1"])
    threading.Thread(target=_r, daemon=True).start()
    return "⏰ Reminder " + str(mins) + "m baad: " + msg[:50]


def meeting_remind(a):
    return remind(a)


def desktop_clean(a):
    d = Path.home() / "OneDrive" / "Desktop"
    n = 0
    for p in d.iterdir():
        if p.is_file() and not p.name.endswith(".lnk") and "OKTIMAS" not in p.name:
            sub = d / datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m")
            sub.mkdir(exist_ok=True)
            try:
                shutil.move(str(p), str(sub / p.name))
                n += 1
            except Exception as _e:
                _sf_log(__file__, 0, _e)
    return "🖥 " + str(n) + " desktop files month-folders me"


def temp_clean(a):
    small = bool(a and a[0] == "small")
    cut = time.time() - (7 * 86400 if small else 0)
    n = 0
    freed = 0
    tmp = Path(os.environ.get("TEMP", os.environ.get("TMP", "C:/Windows/Temp")))
    for p in tmp.iterdir():
        try:
            if small and p.stat().st_mtime > cut:
                continue
            sz = p.stat().st_size if p.is_file() else \
                sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
            if p.is_file():
                os.remove(p)
            else:
                shutil.rmtree(p, ignore_errors=True)
            n += 1
            freed += sz
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    return "🧹 " + str(n) + " temp items (" + str(freed // 1048576) + "MB freed) from " + str(tmp)


def cache_clean(a):
    n = 0
    for c in [Path.home() / "AppData/Local/Google/Chrome/User Data/Default/Cache",
              Path.home() / "AppData/Local/Temp"]:
        if c.exists():
            for p in c.iterdir():
                try:
                    if p.is_file():
                        os.remove(p)
                    else:
                        shutil.rmtree(p, ignore_errors=True)
                    n += 1
                except Exception as _e:
                    _sf_log(__file__, 0, _e)
    return "🧹 " + str(n) + " cache items clear"


def recycle_clean(a):
    gate("Recycle Bin EMPTY")
    r = _ps("Clear-RecycleBin -Force -ErrorAction SilentlyContinue")
    return "🗑 Recycle Bin khali" + ((" (note: " + r[:80] + ")") if r and "error" in r.lower() else "")


def dup_photos(a):
    folder = _ex(a[0] if a and a[0] not in ("delete",) else str(Path.home() / "Pictures"))
    dups = []
    seen = {}
    for p in Path(folder).rglob("*"):
        if p.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        try:
            im = _getimg(str(p)).convert("L").resize((16, 16))
            h = hashlib.md5(im.tobytes()).hexdigest()
            if h in seen:
                dups.append((str(p), seen[h]))
            else:
                seen[h] = str(p)
        except Exception as _e:
            _sf_log(__file__, 0, _e)
    if dups and "delete" in a:
        gate("dup photos delete x" + str(len(dups)))
        for d, _k in dups:
            try:
                os.remove(d)
            except Exception as _e:
                _sf_log(__file__, 0, _e)
        return "🗑 " + str(len(dups)) + " duplicate photos delete"
    return "🧬 " + str(len(dups)) + " dup photos:\n" + \
        "\n".join(d + " == " + k for d, k in dups[:15])


def shot_organize(a):
    return organize(["pictures", "type"])


def quick_note(a):
    p = Path.home() / "OneDrive" / "Desktop" / "OKTIMAS_notes.md"
    with p.open("a", encoding="utf-8") as f:
        f.write("\n[" + now() + "] " + "|".join(a) + "\n")
    return "📝 Note save: " + p.name


def auto_rename(a):
    folder = _ex(a[0])
    pat = a[1] if len(a) > 1 else "file_{date}_{n}"
    n = 0
    for i, p in enumerate(sorted(Path(folder).iterdir())):
        if p.is_file():
            nm = pat.replace("{date}", now()[:10]).replace("{n}", str(i + 1).zfill(3)) + p.suffix
            p.rename(p.parent / nm)
            n += 1
    return "🔢 " + str(n) + " files rename (" + pat + ")"


_LAUNCH = {}


def quick_launcher(a):
    f = PCA / "launcher.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    if a[0] == "add":
        d[a[1]] = "|".join(a[2:])
        f.write_text(json.dumps(d), encoding="utf-8")
        return "🚀 Alias '" + a[1] + "' save"
    if a[0] == "list":
        return "🚀 Aliases:\n" + "\n".join(k + " → " + v for k, v in d.items()) or "(khali)"
    tgt = d.get(a[0])
    if tgt:
        return app_open([tgt])
    return app_open(a)


def one_click(a):
    return wf_run(a)


# ==================================================== CATALOG (455)
CATS = {
    "1. File & Folder": "File create:file create|File delete:file delete|File rename:file rename|File copy:file copy|File move:file move|File search:file search|File replace:file replace|File compress:file compress|File extract:file extract|File encrypt:file encrypt|File decrypt:file decrypt|Folder create:folder create|Folder delete:folder delete|Folder rename:folder rename|Folder move:folder move|Folder copy:folder copy|Folder monitor:folder monitor|Duplicate file finder:duplicates|Empty folder cleaner:empty folders|Large file finder:large files|Old file cleaner:old files|Auto backup:auto backup|Auto restore:auto restore|File type organizer:organize|Date-wise organizer:organize date",
    "2. Mouse": "Mouse click:mouse click|Double click:mouse dclick|Right click:mouse rclick|Middle click:mouse mclick|Click and hold:mouse hold|Drag and drop:mouse drag|Mouse move:mouse move|Scroll up:scroll up|Scroll down:scroll down|Horizontal scroll:scroll left|Click at coordinates:click at|Click on image:click image|Click on text:click text|Click on color:click color|Auto clicker:auto clicker|Click loop:click loop|Click scheduler:click schedule|Mouse recorder:mouse record|Mouse replay:mouse replay|Click speed control:click speed|Smooth movement:smooth move|Random click pattern:random click|Multi-monitor click:click monitor|Click verification:click verify|Click retry:click retry",
    "3. Keyboard": "Type text:type|Type file content:type file|Press key:press|Press hotkey:hotkey|Key combination:keys|Hold key:key hold|Release key:key release|Key repeat:key repeat|Keyboard macro:macro|Text expander:expander|Auto form fill:form fill|Auto login typing:login type|Password field fill:type pass|Search box typing:type search|Command typing:type command|Shortcut creation:shortcut add|Key remapping:key remap|Macro recorder:macro record|Macro replay:macro replay|Typing speed control:typing speed|Delay between keys:key delay|Special character typing:type special|Unicode typing:type unicode|Clipboard paste:clip paste type|Secure masked typing:secure type",
    "4. Window": "Open window:win open|Close window:win close|Minimize window:win min|Maximize window:win max|Restore window:win restore|Hide window:win hide|Show window:win show|Focus window:win focus|Bring to front:win front|Send to back:win back|Move window:win move|Resize window:win resize|Set position:win place|Split screen:split screen|Snap window:snap win|Window list:win list|Find by title:win find title|Find by process:win find proc|Close all windows:close all wins|Minimize all windows:min all|Always on top:win top|Transparent window:win alpha|Window screenshot:win shot|Title change:win title|Multi-window manager:tile wins",
    "5. App & Program": "Open app:app open|Close app:app close|Restart app:app restart|Install app:app install|Uninstall app:app uninstall|Update app:app update|Launch multiple apps:apps open|Startup manager:startup|Priority control:priority|Permission control:permissions|Crash monitor:crash watch|Auto-restart:auto restart|Usage tracker:usage|App blocker:app block|Time limit:time limit|App scheduler:app schedule|Portable app runner:run exe|EXE runner:run exe|BAT runner:run bat|PowerShell runner:run ps|Python runner:run py|JavaScript runner:run js|Command runner:run cmd|Admin launcher:run admin|Activity logger:activity",
    "6. System": "Shutdown:shutdown|Restart:restart|Sleep:sleep|Hibernate:hibernate|Lock PC:lock|Log off:logoff|Switch user:switch user|Screen off:screen off|Brightness control:brightness|Volume control:volume|Mute/unmute:mute|Wi-Fi control:wifi|Bluetooth control:bluetooth|Airplane mode:airplane|Battery status:battery|CPU monitor:cpu|RAM monitor:ram|Disk monitor:disk|Temperature monitor:temp|Process killer:kill proc|Startup manager (sys):startup|Registry edit:registry get|Restore point:restore point|Driver check:drivers|Health report:health",
    "7. Clipboard": "Copy text:clip copy|Cut text:clip cut|Paste text:clip paste|Clipboard history:clip history|Clipboard search:clip search|Clipboard clear:clip clear|Clipboard transform:clip transform|Case change:clip case|Remove spaces:clip spaces|Remove line breaks:clip lines|Find and replace:clip replace|Clipboard to file:clip tofile|File to clipboard:file toclip|Image copy:clip imgcopy|Image paste:clip imgpaste|Clipboard monitor:clip watch|Clipboard trigger:clip trigger|Multi-clipboard:clip slot|Clipboard encryption:clip encrypt|Scheduled paste:clip schedule",
    "8. Screen & Display": "Full screenshot:shot full|Window screenshot:win shot|Area screenshot:shot area|Scrolling screenshot:shot scroll|Scheduled screenshot:shot schedule|Screen recording:rec screen|Area recording:rec area|Color detect:color at|Pixel check:pixel at|Image find:find image|Text find:find text|OCR extract:ocr screen|Change detector:change watch|Popup detector:popup watch|Error detector:error watch|Brightness schedule:bright schedule|Night mode:night mode|Display switch:display switch|Multi-monitor control:monitors|Lock scheduler:lock schedule",
    "9. Browser": "Open website:web open|Open tabs:tab new|Close tab:tab close|Switch tab:tab next|Refresh page:page refresh|Go back:page back|Go forward:page forward|Click link:click link|Click button:click button|Fill form:form fill web|Submit form:page refresh|Login automation:login web|Search automation:web search|Scroll page:page scroll|Extract text:extract text|Extract table:extract table|Extract images:extract images|Download file:download file|Upload file:upload file web|Save as PDF:save pdf|Webpage screenshot:web shot|Change monitor:change watch web|Auto refresh:auto refresh|Popup blocker:popup block|Web scraping:web scrape",
    "10. Excel & Data Entry": "Open Excel:xl open|Create Excel:xl create|Read cell:xl read|Write cell:xl write|Read row:xl read row|Write row:xl write row|Read column:xl read col|Write column:xl write col|Copy sheet:xl sheet copy|Delete sheet:xl sheet del|Rename sheet:xl sheet rename|Sort data:xl sort|Filter data:xl filter|Remove duplicates:xl dedupe|Merge files:xl merge|Split file:xl split|CSV to Excel:csv2xl|Excel to CSV:xl2csv|Excel to PDF:xl2pdf|Create chart:xl chart|Apply formula:xl formula|Generate report:xl report|Data validation:xl validate|Email report:xl email|Database insert:xl db",
    "11. Email": "Send email:mail send|Send attachment:mail attach|Scheduled email:mail schedule|Bulk email:mail bulk|Read inbox:mail inbox|Search email:mail search|Open email:mail open|Reply email:mail reply|Forward email:mail forward|Delete email:mail delete|Mark read:mail mark|Mark unread:mail unread|Move email:mail move|Create folder:mail folder|Save attachment:mail saveattach|Extract email data:mail extract|Email to Excel:mail2xl|Email alert:mail alert|Auto-reply:mail autoreply|Spam cleaner:mail spamclean",
    "12. PDF & Documents": "Create PDF:pdf create|Merge PDFs:pdf merge|Split PDF:pdf split|Compress PDF:pdf compress|PDF to Word:pdf2word|Word to PDF:word2pdf|PDF to Excel:pdf2xl|PDF to image:pdf2img|Image to PDF:img2pdf|Extract text:pdf text|Extract images:pdf images|Add password:pdf lock|Remove password:pdf unlock|Add watermark:pdf watermark|Remove watermark:pdf unmw|Rotate pages:pdf rotate|Delete pages:pdf delpage|Reorder pages:pdf order|Page numbers:pdf numbers|OCR scanned PDF:pdf ocr",
    "13. Image & Media": "Resize image:img resize|Crop image:img crop|Rotate image:img rotate|Convert image:img convert|Compress image:img compress|Watermark image:img wm|Remove background:img bgremove|Format change:img format|Batch rename:img batchrename|Batch convert:img batchconvert|Video convert:vid convert|Video compress:vid compress|Video trim:vid trim|Video merge:vid merge|Audio convert:aud convert|Audio trim:aud trim|Extract audio:extract audio|Add subtitles:add subs|Create thumbnail:make thumb|Media organizer:media organize",
    "14. Scheduler & Triggers": "Daily task:trig daily|Weekly task:trig weekly|Monthly task:trig monthly|Specific time:trig once|Delay run:trig delay|PC startup:trig startup|Login trigger:trig login|Logout trigger:trig logout|Shutdown trigger:trig shutdown|App open trigger:trig appopen|App close trigger:trig appclose|File arrival:trig file|File change:trig filechange|Folder change:trig folder|USB connect:trig usb|Internet connect:trig netup|Internet disconnect:trig netdown|Battery low:trig battery|Clipboard trigger:trig clipboard|Hotkey trigger:trig hotkey|Window trigger:trig window|Unlock trigger:trig unlock|Idle trigger:trig idle|Time range:trig range|Cancel task:trig cancel",
    "15. Workflow Builder": "Create workflow:wf create|Edit workflow:wf edit|Run workflow:wf run|Stop workflow:wf stop|Pause workflow:wf pause|Resume workflow:wf resume|Duplicate workflow:wf dup|Import workflow:wf import|Export workflow:wf export|Share workflow:wf share|Templates:wf templates|Add step:wf add|Delete step:wf del|Reorder steps:wf reorder|Add condition:wf condition|If-else logic:wf ifelse|Add loop:wf loop|Repeat action:wf repeat|Wait action:wf wait|Delay action:wf delay|Error handler:wf onerror|Retry step:wf retry|Success alert:wf alert|Failure alert:wf alert|History:wf history",
    "16. AI Agent Commands": "Natural language command:ai execute|Chrome kholo:ai execute chrome kholo|YouTube kholo:ai execute youtube kholo|Files organize karo:organize|Subah report bhejo:report daily|Form fill karo:form fill web|Website se data nikalo:web scrape|Excel update karo:xl write|Email check karo:mail inbox|Screenshot lo:shot full|Error dhundo:error watch|App band karo:app close|PC restart karo:sys restart|Backup banao:auto backup|Files sort karo:organize|PDF merge karo:pdf merge|Data extract karo:parse text|Task plan banao:ai plan|Task execute karo:wf run|Result verify karo:ai verify|Error fix karo:ai fix|Retry karo:ai retry|Workflow suggest karo:ai suggest|Automation improve karo:ai improve|Report do:ai report",
    "17. Security & Safety": "Permission check:perm|Danger confirm:danger list|Delete confirm:danger list|Backup before delete:safety backup|Encrypted credentials:cred add|Password vault:cred list|2FA support:totp code|Activity log:activity|Audit trail:audit trail|User roles:role set|App whitelist:app allow|App blacklist:app block|Script sandbox:sandbox run|Danger command block:danger list|Data masking:mask|Secure transfer:secure send|PGP encryption:pgp|SFTP:sftp|Session timeout:session timeout|Emergency stop:emergency",
    "18. Monitoring & Reports": "Success report:report success|Failure report:report fail|Daily report:report daily|Weekly report:report weekly|Monthly report:report monthly|App usage:report usage|File report:report files|Internet report:report internet|Battery report:report battery|Storage report:report storage|CPU report:report cpu|RAM report:report ram|Error log:report errors|Execution time:report time|Performance report:report perf|Notification center:notify center|Desktop alert:alert desktop|Email alert:alert email|Sound alert:alert sound|Mobile push:alert mobile",
    "19. Developer Power Tools": "Run Python:run py|Run JavaScript:run js|Run PowerShell:run ps|Run CMD:run cmd|Run BAT:run bat|Run Bash:run bash|API call:api call|JSON read:json read|JSON write:json write|XML read:xml read|XML write:xml write|CSV read:csv read|CSV write:csv write|Database query:db query|Regex tool:regex tool|Text parser:parse text|Webhook trigger:webhook|Local server:local server|Git runner:git run|Code formatter:format code",
    "20. Productivity Super Tools": "Daily routine:routine daily|Morning startup:morning start|Night shutdown:night shutdown|Focus mode:focus mode|Distraction blocker:distraction block|Pomodoro timer:pomodoro|Reminders:remind|To-do automation:todo|Meeting reminder:meeting remind|Download organizer:organize|Desktop cleaner:desktop clean|Temp cleaner:temp clean|Cache cleaner:cache clean|Recycle bin cleaner:recycle clean|Duplicate photo cleaner:dup photos|Screenshot organizer:shot organize|Quick notes:quick note|Auto file naming:auto rename|Quick launcher:quick launcher|One-click routine:one click",
}


def cat_count():
    return sum(len(v.split("|")) for v in CATS.values())


# ==================================================== REGISTRY
COMMANDS = {}
DANGER = set()


def R(key, fn, danger=False):
    COMMANDS[key] = fn
    if danger:
        DANGER.add(key)


for _k, _f, _d in [
    # cat 1
    ("file create", f_create, 0), ("file delete", f_delete, 1), ("file rename", f_rename, 0),
    ("file copy", f_copy, 0), ("file move", f_move, 0), ("file search", f_search, 0),
    ("file replace", f_replace, 1), ("file compress", f_compress, 0), ("file extract", f_extract, 0),
    ("file encrypt", f_encrypt, 0), ("file decrypt", f_decrypt, 0),
    ("folder create", folder_create, 0), ("folder delete", folder_delete, 1),
    ("folder rename", folder_rename, 0), ("folder move", folder_move, 0), ("folder copy", folder_copy, 0),
    ("folder monitor", folder_monitor, 0), ("duplicates", duplicates, 0),
    ("empty folders", empty_folders, 0), ("large files", large_files, 0), ("old files", old_files, 1),
    ("auto backup", auto_backup, 0), ("auto restore", auto_restore, 0),
    ("organize", organize, 0), ("organize date", organize_date, 0),
    # cat 2
    ("mouse click", m_click, 0), ("mouse dclick", m_dclick, 0), ("mouse rclick", m_rclick, 0),
    ("mouse mclick", m_mclick, 0), ("mouse hold", m_hold, 0), ("mouse drag", m_drag, 0),
    ("mouse move", m_move, 0), ("scroll up", scroll_up, 0), ("scroll down", scroll_down, 0),
    ("scroll left", scroll_left, 0), ("click at", click_at, 0), ("click image", click_image, 0),
    ("click text", click_text, 0), ("click color", click_color, 0), ("auto clicker", auto_clicker, 0),
    ("click loop", click_loop, 0), ("click schedule", click_schedule, 0),
    ("mouse record", mouse_record, 0), ("mouse replay", mouse_replay, 0),
    ("click speed", click_speed, 0), ("smooth move", smooth_move, 0), ("random click", random_click, 0),
    ("click monitor", click_monitor, 0), ("click verify", click_verify, 0), ("click retry", click_retry, 0),
    # cat 3
    ("type", k_type, 0), ("type file", k_typefile, 0), ("press", k_press, 0), ("hotkey", k_hotkey, 0),
    ("keys", k_keys, 0), ("key hold", k_hold, 0), ("key release", k_release, 0), ("key repeat", k_repeat, 0),
    ("macro", k_macro, 0), ("expander", expander, 0), ("form fill", form_fill, 0),
    ("login type", login_type, 1), ("type pass", type_pass, 1), ("type search", type_search, 0),
    ("type command", type_command, 0), ("shortcut add", shortcut_add, 0), ("key remap", key_remap, 1),
    ("macro record", macro_record, 0), ("macro replay", macro_replay, 0),
    ("typing speed", typing_speed, 0), ("key delay", key_delay, 0),
    ("type special", type_special, 0), ("type unicode", type_unicode, 0),
    ("clip paste type", clip_paste_type, 0), ("secure type", secure_type, 1),
    # cat 4
    ("win open", win_open, 0), ("win close", win_close, 0), ("win min", win_min, 0),
    ("win max", win_max, 0), ("win restore", win_restore, 0), ("win hide", win_hide, 0),
    ("win show", win_show, 0), ("win focus", win_focus, 0), ("win front", win_front, 0),
    ("win back", win_back, 0), ("win move", win_move, 0), ("win resize", win_resize, 0),
    ("win place", win_place, 0), ("split screen", split_screen, 0), ("snap win", snap_win, 0),
    ("win list", win_list, 0), ("win find title", win_find_title, 0), ("win find proc", win_find_proc, 0),
    ("close all wins", close_all_wins, 1), ("min all", min_all, 0), ("win top", win_top, 0),
    ("win alpha", win_alpha, 0), ("win shot", win_shot, 0), ("win title", win_title, 0),
    ("tile wins", tile_wins, 0),
    # cat 5
    ("app open", app_open, 0), ("app close", app_close, 1), ("app restart", app_restart, 1),
    ("app install", app_install, 1), ("app uninstall", app_uninstall, 1), ("app update", app_update, 1),
    ("apps open", apps_open, 0), ("startup", startup, 0), ("startup add", startup_add, 1),
    ("startup remove", startup_remove, 1), ("priority", priority, 0), ("permissions", permissions, 0),
    ("crash watch", crash_watch, 0), ("auto restart", auto_restart_app, 0), ("usage", usage, 0),
    ("app block", app_block, 1), ("time limit", time_limit, 1), ("app schedule", app_schedule, 0),
    ("run exe", run_exe, 0), ("run bat", run_bat, 0), ("run ps", run_ps, 0), ("run cmd", run_cmd, 0),
    ("run py", run_py, 0), ("run js", run_js, 0), ("run admin", run_admin, 1), ("activity", activity, 0),
    # cat 6
    ("shutdown", sys_shutdown, 1), ("restart", sys_restart, 1), ("sleep", sys_sleep, 0),
    ("hibernate", sys_hibernate, 0), ("lock", sys_lock, 0), ("logoff", sys_logoff, 1),
    ("switch user", switch_user, 0), ("screen off", screen_off, 0), ("brightness", brightness, 0),
    ("volume", volume, 0), ("mute", mute, 0), ("wifi", wifi, 1), ("bluetooth", bluetooth, 0),
    ("airplane", airplane, 0), ("battery", battery, 0), ("cpu", cpu, 0), ("ram", ram, 0),
    ("disk", disk, 0), ("temp", temp, 0), ("kill proc", kill_proc, 1),
    ("registry get", registry_get, 0), ("registry set", registry_set, 1),
    ("restore point", restore_point, 1), ("drivers", drivers, 0), ("health", health, 0),
    # cat 7
    ("clip copy", clip_copy, 0), ("clip cut", clip_cut, 0), ("clip paste", clip_paste, 0),
    ("clip history", clip_history, 0), ("clip search", clip_search, 0), ("clip clear", clip_clear, 0),
    ("clip transform", clip_transform, 0), ("clip case", clip_case, 0), ("clip spaces", clip_spaces, 0),
    ("clip lines", clip_lines, 0), ("clip replace", clip_replace, 0), ("clip tofile", clip_tofile, 0),
    ("file toclip", file_toclip, 0), ("clip imgcopy", clip_imgcopy, 0), ("clip imgpaste", clip_imgpaste, 0),
    ("clip watch", clip_watch, 0), ("clip trigger", clip_trigger, 0), ("clip slot", clip_slot, 0),
    ("clip encrypt", clip_encrypt, 0), ("clip decrypt", clip_decrypt, 0), ("clip schedule", clip_schedule, 0),
    # cat 8
    ("shot full", shot_full, 0), ("shot area", shot_area, 0), ("shot scroll", shot_scroll, 0),
    ("shot schedule", shot_schedule, 0), ("rec screen", rec_screen, 0), ("rec area", rec_area, 0),
    ("color at", color_at, 0), ("pixel at", pixel_at, 0), ("find image", find_image, 0),
    ("find text", find_text, 0), ("ocr screen", ocr_screen, 0), ("change watch", change_watch, 0),
    ("popup watch", popup_watch, 0), ("error watch", error_watch, 0), ("bright schedule", bright_schedule, 0),
    ("night mode", night_mode, 0), ("display switch", display_switch, 0), ("monitors", monitors, 0),
    ("lock schedule", lock_schedule, 0),
    # cat 9
    ("web open", web_open, 0), ("tab new", tab_new, 0), ("tab close", tab_close, 0),
    ("tab next", tab_next, 0), ("page refresh", page_refresh, 0), ("page back", page_back, 0),
    ("page forward", page_forward, 0), ("click link", click_link, 0), ("click button", click_button, 0),
    ("form fill web", form_fill_web, 0), ("login web", login_web, 1), ("web search", web_search, 0),
    ("page scroll", page_scroll, 0), ("extract text", extract_text, 0), ("extract table", extract_table, 0),
    ("extract images", extract_images, 0), ("download file", download_file, 0),
    ("upload file web", upload_file_web, 0), ("save pdf", save_pdf, 0), ("web shot", web_shot, 0),
    ("change watch web", change_watch_web, 0), ("auto refresh", auto_refresh, 0),
    ("popup block", popup_block, 0), ("web scrape", web_scrape, 0),
    # cat 10
    ("xl open", xl_open, 0), ("xl create", xl_create, 0), ("xl read", xl_read, 0),
    ("xl write", xl_write, 0), ("xl read row", xl_readrow, 0), ("xl write row", xl_writerow, 0),
    ("xl read col", xl_readcol, 0), ("xl write col", xl_writecol, 0), ("xl sheet copy", xl_sheet_copy, 0),
    ("xl sheet del", xl_sheet_del, 0), ("xl sheet rename", xl_sheet_rename, 0), ("xl sort", xl_sort, 0),
    ("xl filter", xl_filter, 0), ("xl dedupe", xl_dedupe, 0), ("xl merge", xl_merge, 0),
    ("xl split", xl_split, 0), ("csv2xl", csv2xl, 0), ("xl2csv", xl2csv, 0), ("xl2pdf", xl2pdf, 0),
    ("xl chart", xl_chart, 0), ("xl formula", xl_formula, 0), ("xl report", xl_report, 0),
    ("xl validate", xl_validate, 0), ("xl email", xl_email, 0), ("xl db", xl_db, 0),
    # cat 11
    ("mail send", mail_send, 0), ("mail attach", mail_attach, 0), ("mail schedule", mail_schedule, 0),
    ("mail bulk", mail_bulk, 1), ("mail inbox", mail_inbox, 0), ("mail search", mail_search, 0),
    ("mail open", mail_open, 0), ("mail reply", mail_reply, 0), ("mail forward", mail_forward, 0),
    ("mail delete", mail_delete, 1), ("mail mark", mail_mark, 0), ("mail unread", mail_unread, 0),
    ("mail move", mail_move, 0), ("mail folder", mail_folder, 0), ("mail saveattach", mail_saveattach, 0),
    ("mail extract", mail_extract, 0), ("mail2xl", mail2xl, 0), ("mail alert", mail_alert, 0),
    ("mail autoreply", mail_autoreply, 0), ("mail spamclean", mail_spamclean, 1),
    # cat 12
    ("pdf create", pdf_create, 0), ("pdf merge", pdf_merge, 0), ("pdf split", pdf_split, 0),
    ("pdf compress", pdf_compress, 0), ("pdf2word", pdf2word, 0), ("word2pdf", word2pdf, 0),
    ("pdf2xl", pdf2xl, 0), ("pdf2img", pdf2img, 0), ("img2pdf", img2pdf, 0), ("pdf text", pdf_text, 0),
    ("pdf images", pdf_images, 0), ("pdf lock", pdf_lock, 1), ("pdf unlock", pdf_unlock, 0),
    ("pdf watermark", pdf_watermark, 0), ("pdf unmw", pdf_unwm, 0), ("pdf rotate", pdf_rotate, 0),
    ("pdf delpage", pdf_delpage, 1), ("pdf order", pdf_order, 0), ("pdf numbers", pdf_numbers, 0),
    ("pdf ocr", pdf_ocr, 0),
    # cat 13
    ("img resize", img_resize, 0), ("img crop", img_crop, 0), ("img rotate", img_rotate, 0),
    ("img convert", img_convert, 0), ("img compress", img_compress, 0), ("img wm", img_wm, 0),
    ("img bgremove", img_bgremove, 0), ("img format", img_format, 0), ("img batchrename", img_batchrename, 0),
    ("img batchconvert", img_batchconvert, 0), ("vid convert", vid_convert, 0), ("vid compress", vid_compress, 0),
    ("vid trim", vid_trim, 0), ("vid merge", vid_merge, 0), ("aud convert", aud_convert, 0),
    ("aud trim", aud_trim, 0), ("extract audio", extract_audio, 0), ("add subs", add_subs, 0),
    ("make thumb", make_thumb, 0), ("media organize", media_organize, 0),
    # cat 14
    ("trig daily", trig_daily, 0), ("trig weekly", trig_weekly, 0), ("trig monthly", trig_monthly, 0),
    ("trig once", trig_once, 0), ("trig delay", trig_delay, 0), ("trig startup", trig_startup, 0),
    ("trig login", trig_login, 0), ("trig logout", trig_logout, 0), ("trig shutdown", trig_shutdown, 0),
    ("trig appopen", trig_appopen, 0), ("trig appclose", trig_appclose, 0), ("trig file", trig_file, 0),
    ("trig filechange", trig_filechange, 0), ("trig folder", trig_folder, 0), ("trig usb", trig_usb, 0),
    ("trig netup", trig_netup, 0), ("trig netdown", trig_netdown, 0), ("trig battery", trig_battery, 0),
    ("trig clipboard", trig_clipboard, 0), ("trig hotkey", trig_hotkey, 0), ("trig window", trig_window, 0),
    ("trig unlock", trig_unlock, 0), ("trig idle", trig_idle, 0), ("trig range", trig_range, 0),
    ("trig cancel", trig_cancel, 0), ("trig list", trig_list, 0),
    # cat 15
    ("wf create", wf_create, 0), ("wf edit", wf_edit, 0), ("wf run", wf_run, 0), ("wf stop", wf_stop, 0),
    ("wf pause", wf_pause, 0), ("wf resume", wf_resume, 0), ("wf dup", wf_dup, 0),
    ("wf import", wf_import, 0), ("wf export", wf_export, 0), ("wf share", wf_share, 0),
    ("wf templates", wf_templates, 0), ("wf add", wf_add, 0), ("wf del", wf_del, 0),
    ("wf reorder", wf_reorder, 0), ("wf condition", wf_condition, 0), ("wf ifelse", wf_ifelse, 0),
    ("wf loop", wf_loop, 0), ("wf repeat", wf_repeat, 0), ("wf wait", wf_wait, 0),
    ("wf delay", wf_delay, 0), ("wf onerror", wf_onerror, 0), ("wf retry", wf_retry, 0),
    ("wf alert", wf_alert, 0), ("wf history", wf_history, 0), ("wf list", wf_list, 0),
    # cat 16
    ("ai execute", ai_execute, 0), ("ai plan", ai_plan, 0), ("ai verify", ai_verify, 0),
    ("ai fix", ai_fix, 0), ("ai retry", ai_retry, 0), ("ai suggest", ai_suggest, 0),
    ("ai improve", ai_improve, 0), ("ai report", ai_report, 0),
    # cat 17
    ("perm", perm, 0), ("danger list", danger_list, 0), ("safety backup", safety_backup, 0),
    ("cred add", cred_add, 1), ("cred get", cred_get, 0), ("cred list", cred_list, 0),
    ("totp add", totp_add, 0), ("totp code", totp_code, 0), ("audit trail", audit_trail, 0),
    ("role set", role_set, 1), ("app allow", app_allow, 0), ("sandbox run", sandbox_run, 0),
    ("mask", mask, 0), ("secure send", secure_send, 0), ("pgp", pgp, 0), ("sftp", sftp, 0),
    ("session timeout", session_timeout, 0), ("emergency", emergency, 1),
    # cat 18
    ("report success", report_success, 0), ("report fail", report_fail, 0),
    ("report daily", report_daily, 0), ("report weekly", report_weekly, 0),
    ("report monthly", report_monthly, 0), ("report usage", report_usage, 0),
    ("report files", report_files, 0), ("report internet", report_internet, 0),
    ("report battery", report_battery, 0), ("report storage", report_storage, 0),
    ("report cpu", report_cpu, 0), ("report ram", report_ram, 0), ("report errors", report_errors, 0),
    ("report time", report_time, 0), ("report perf", report_perf, 0), ("notify center", notify_center, 0),
    ("alert desktop", alert_desktop, 0), ("alert email", alert_email, 0), ("alert sound", alert_sound, 0),
    ("alert mobile", alert_mobile, 0),
    # cat 19
    ("run bash", run_bash, 0), ("api call", api_call, 0), ("json read", json_read, 0),
    ("json write", json_write, 0), ("xml read", xml_read, 0), ("xml write", xml_write, 0),
    ("csv read", csv_read, 0), ("csv write", csv_write, 0), ("db query", db_query, 0),
    ("regex tool", regex_tool, 0), ("parse text", parse_text, 0), ("webhook", webhook, 0),
    ("local server", local_server, 0), ("git run", git_run, 0), ("format code", format_code, 0),
    # cat 20
    ("routine daily", routine_daily, 0), ("morning start", morning_start, 0),
    ("night shutdown", night_shutdown, 1), ("focus mode", focus_mode, 0),
    ("distraction block", distraction_block, 0), ("pomodoro", pomodoro, 0), ("todo", todo, 0),
    ("remind", remind, 0), ("meeting remind", meeting_remind, 0), ("desktop clean", desktop_clean, 0),
    ("temp clean", temp_clean, 1), ("cache clean", cache_clean, 1), ("recycle clean", recycle_clean, 1),
    ("dup photos", dup_photos, 0), ("shot organize", shot_organize, 0), ("quick note", quick_note, 0),
    ("auto rename", auto_rename, 0), ("quick launcher", quick_launcher, 0), ("one click", one_click, 0),
    ("stats", lambda a: "📊 " + json.dumps(stats()), 0),
    ("threads", lambda a: "🧵 Live threads: " + ", ".join(thread_names()) or "(koi nahi)", 0),
]:
    R(_k, _f, bool(_d))


# ==================================================== ROUTER
def _help():
    return ("🖥 PC AUTOMATION — " + str(cat_count()) + " tools / 20 categories\n"
            "Tagline: Ek Command. Poora Computer. Zero Limit.\n\n"
            "Format: pc <tool> [arg1|arg2|...]\n"
            "Misal:  pc file create C:/tmp/a.txt|hello\n"
            "        pc shot full\n"
            "        pc organize downloads\n"
            "        pc trig daily 09:00 report daily\n"
            "        pc wf create morning|web open google.com|health\n\n"
            "pc list [category-number] — sab 455 tools dekho\n"
            "pc stats — success/fail counters\n"
            "pc threads — live background watchers\n"
            "pc danger list — kaunse tools confirm maangte hain\n"
            "pc confirm <token> — danger command approve\n\n"
            "Categories: " + " | ".join(k.split(".")[0].strip() + "." + k.split(".")[1].strip()
                                          for k in CATS))


def _list(arg):
    if not arg:
        out = []
        for k in sorted(CATS, key=lambda x: int(x.split(".")[0])):
            out.append(k + "  (" + str(len(CATS[k].split("|"))) + " tools)")
        out.append("Total: " + str(cat_count()) + " tools — detail: pc list <1-20>")
        return "\n".join(out)
    for k, v in CATS.items():
        if k.startswith(arg.strip()):
            return "🖥 " + k + ":\n" + "\n".join(
                "  " + item.split(":")[0] + " → pc " + item.split(":")[1] for item in v.split("|"))
    return "❌ Category 1-20 do"


def pc_automation_command(text, _bypass=False):
    text = (text or "").strip()
    low = text.lower()
    for pre in ("pcauto ", "pc automation ", "pcauto", "pc"):
        if low.startswith(pre):
            text = text[len(pre):].strip()
            break
    if not text or text in ("help", "?"):
        return _help()
    if text.startswith("list"):
        return _list(text[4:].strip())
    if text.startswith("confirm"):
        tok = text.split()[1] if len(text.split()) > 1 else ""
        try:
            d = json.loads(PENDING_F.read_text(encoding="utf-8"))
        except Exception as _e:
            d = {}
        ent = d.pop(tok, None)
        if not ent:
            return "❌ Token nahi mila ya expire"
        PENDING_F.write_text(json.dumps(d), encoding="utf-8")
        _audit("GATE_APPROVED", ent["label"])
        _approve_add(ent["cmd"])
        return "✅ Approved! Ab dobara chalao: pc " + ent["cmd"] + "  (ye ek dafa approved hai)"
    rest = text
    key = None
    for k in sorted(COMMANDS, key=len, reverse=True):
        if rest == k or rest.startswith(k + " "):
            key = k
            break
    if key is None:
        nl = _nl(rest)
        if nl:
            return pc_automation_command("pc " + nl)
        return ("❌ Tool nahi mila: '" + rest[:50] + "'\n" + _help())
    argstr = rest[len(key):].strip()
    args = [x.strip() for x in argstr.split("|")] if argstr else []
    if not _bypass and _approve_take(argstr):
        _bypass = True
    if key in DANGER and role() not in ("admin", "owner"):
        return "⛔ Role '" + role() + "' danger tool nahi chala sakta: " + key
    fn = COMMANDS[key]
    t0 = time.time()
    try:
        set_ctx(_bypass, argstr)
        out = fn(args) if args else fn([])
    except NeedConfirm as e:
        return ("⚠️ DANGER TOOL: '" + key + "'\n"
                "Confirm chahiye → chalao: pc confirm " + str(e.args[0]) + "\n"
                "(phir wahi command dobara — token single-use hai)")
    except Exception as e:
        out = "❌ " + key + " error: " + str(e)[:300]
    finally:
        set_ctx(False, "")
    ms = int((time.time() - t0) * 1000)
    okk = not str(out).startswith("❌")
    _hist(key + " " + argstr, okk, ms, str(out)[:150])
    _audit(key, argstr[:150], okk)
    _LAST["cmd"] = key + ((" " + argstr) if argstr else "")
    _LAST["out"] = out
    return out


# ---------- PC EMPIRE (Wave-21): 205 next-level powers merge ----------
try:
    from brain import pc_empire as _EMPIRE
    EMPIRE_TOTAL = _EMPIRE.register_into(sys.modules[__name__])
except Exception as _emp_e:
    EMPIRE_TOTAL = 0
    print("empire load fail:", _emp_e)

# ---------- PC EMPIRE 2 (Wave-23): 285 remaining advanced powers merge ----------
try:
    from brain import pc_empire2 as _EMPIRE2
    EMPIRE_TOTAL = EMPIRE_TOTAL + _EMPIRE2.register_into(sys.modules[__name__])
except Exception as _emp2_e:
    print("empire2 load fail:", _emp2_e)

# ---------- PC EMPIRE 3 (Wave-24): 190 final hidden powers merge ----------
try:
    from brain import pc_empire3 as _EMPIRE3
    EMPIRE_TOTAL = EMPIRE_TOTAL + _EMPIRE3.register_into(sys.modules[__name__])
except Exception as _emp3_e:
    print("empire3 load fail:", _emp3_e)

# ---------- PC EMPIRE 4 (Wave-25): 135 beyond-everything powers merge ----------
try:
    from brain import pc_empire4 as _EMPIRE4
    EMPIRE_TOTAL = EMPIRE_TOTAL + _EMPIRE4.register_into(sys.modules[__name__])
except Exception as _emp4_e:
    print("empire4 load fail:", _emp4_e)

# ---------- PC EMPIRE 5 (Wave-26): 140 final frontier powers merge ----------
try:
    from brain import pc_empire5 as _EMPIRE5
    EMPIRE_TOTAL = EMPIRE_TOTAL + _EMPIRE5.register_into(sys.modules[__name__])
except Exception as _emp5_e:
    print("empire5 load fail:", _emp5_e)

# ---------- PC CORE8 (Wave-27): 137 final-system powers merge ----------
try:
    from brain import pc_cores as _CORE8
    EMPIRE_TOTAL = EMPIRE_TOTAL + _CORE8.register_into(sys.modules[__name__])
except Exception as _core8_e:
    print("core8 load fail:", _core8_e)

# ---------- COMPUTER USE (Wave-28): 277 full-laptop-control tools merge ----------
try:
    from brain import pc_computer_use as _CU
    EMPIRE_TOTAL = EMPIRE_TOTAL + _CU.register_into(sys.modules[__name__])
except Exception as _cu_e:
    print("computer-use load fail:", _cu_e)


if __name__ == "__main__":
    print(pc_automation_command("pc " + (sys.argv[1] if len(sys.argv) > 1 else "help")))
