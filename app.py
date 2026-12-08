import hashlib
import json
import os
from html import escape

import streamlit as st

from syllabus import SYLLABUS

DB_FILE = "data_store.json"
CREATOR = "Ansh Tyagi"
ICONS = ["◆", "❖", "✦", "◈", "❂", "✧"]

st.set_page_config(page_title="AKTU IT · Topic Atelier", page_icon="🏛️", layout="centered")

CSS = """
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500;600;700&family=Inter:wght@300;400;600&display=swap" rel="stylesheet">
<style>
#MainMenu, footer, header {visibility: hidden;}
.stApp {background: radial-gradient(ellipse at top, #1c1708 0%, #0b0b0b 55%, #050505 100%); color: #f5f1e8; font-family: 'Inter', sans-serif;}
h1, h2, h3 {font-family: 'Cormorant Garamond', serif !important; color: #f5f1e8 !important;}
.block-container {max-width: 760px; padding-top: 2rem; padding-bottom: 4rem;}
.hero {text-align: center; padding: 70px 10px 30px;}
.eyebrow {letter-spacing: 6px; color: #D4AF37; font-size: 12px; text-transform: uppercase;}
.hero-title {font-family: 'Cormorant Garamond', serif; font-size: 58px; font-weight: 600; margin: 14px 0 6px; line-height: 1.05;}
.hero-title span {background: linear-gradient(90deg, #8a6d1d, #f5e3a0, #D4AF37); -webkit-background-clip: text; color: transparent;}
.hero-sub {color: #a8a293; font-size: 15px; font-weight: 300;}
.divider {width: 120px; height: 1px; margin: 26px auto; background: linear-gradient(90deg, transparent, #D4AF37, transparent);}
.creator {border: 1px solid rgba(212,175,55,0.35); border-radius: 22px; padding: 26px; text-align: center; background: linear-gradient(145deg, #161616, #0d0d0d); margin: 10px auto 30px; max-width: 460px;}
.creator .label {color: #a8a293; font-size: 12px; letter-spacing: 3px; text-transform: uppercase;}
.creator .name {font-family: 'Cormorant Garamond', serif; font-size: 34px; color: #D4AF37; margin-top: 6px;}
.card {position: relative; background: linear-gradient(145deg, #171717, #0e0e0e); border: 1px solid rgba(212,175,55,0.22); border-radius: 18px; padding: 22px 26px 20px; margin: 6px 0 4px; box-shadow: 0 12px 30px rgba(0,0,0,0.55);}
.card-icon {color: #D4AF37; font-size: 14px;}
.card-title {font-family: 'Cormorant Garamond', serif; font-size: 23px; font-weight: 600; margin-top: 2px;}
.card-sub {color: #a8a293; font-size: 13px; margin-top: 4px;}
.card-pct {position: absolute; right: 26px; top: 18px; font-family: 'Cormorant Garamond', serif; font-size: 30px; color: #D4AF37;}
.bar-bg {background: #262626; height: 6px; border-radius: 6px; overflow: hidden; margin-top: 14px;}
.bar-fg {background: linear-gradient(90deg, #7a5f15, #D4AF37, #f5e3a0); height: 100%; border-radius: 6px;}
.done-tag {color: #d4af37; font-size: 11px; letter-spacing: 2px; text-transform: uppercase; margin-left: 8px;}
.section-title {font-family: 'Cormorant Garamond', serif; font-size: 30px; font-weight: 600; margin: 6px 0 2px;}
.crumb {color: #D4AF37; font-size: 11px; letter-spacing: 3px; text-transform: uppercase;}
div.stButton > button {background: transparent; color: #D4AF37; border: 1px solid #D4AF37; border-radius: 30px; padding: 6px 22px; letter-spacing: 1px; font-size: 13px; transition: all 0.25s ease;}
div.stButton > button:hover {background: #D4AF37; color: #0b0b0b; border-color: #D4AF37; box-shadow: 0 0 18px rgba(212,175,55,0.45);}
div.stButton > button:focus {box-shadow: none; color: #0b0b0b;}
div.stButton > button[kind="primary"] {background: linear-gradient(90deg, #8a6d1d, #D4AF37); color: #0b0b0b; border: none; font-weight: 600;}
div[data-testid="stTextInput"] input {background: #111 !important; color: #f5f1e8 !important; border: 1px solid rgba(212,175,55,0.4) !important; border-radius: 12px !important;}
div[data-testid="stCheckbox"] label p {font-size: 16px; color: #f5f1e8;}
div[data-testid="stCheckbox"] {background: #121212; border: 1px solid rgba(212,175,55,0.15); border-radius: 14px; padding: 12px 16px; margin-bottom: 8px;}
div[data-testid="stCheckbox"]:hover {border-color: rgba(212,175,55,0.5);}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------------------------------------
# STORAGE (one file, one entry per person)
# ------------------------------------------------------------
def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)


def make_pin_hash(name, pin):
    return hashlib.sha256(f"{name.strip().lower()}:{pin}".encode("utf-8")).hexdigest()


def user_key():
    return st.session_state.user.strip().lower()


def persist():
    db = load_db()
    db[user_key()]["progress"] = st.session_state.progress
    save_db(db)


# ------------------------------------------------------------
# PROGRESS MATH
# ------------------------------------------------------------
def count_topics(progress, subject, unit=None):
    units = [unit] if unit else SYLLABUS[subject].keys()
    done = total = 0
    for u in units:
        for topic in SYLLABUS[subject][u]:
            total += 1
            if progress.get(subject, {}).get(u, {}).get(topic, False):
                done += 1
    return done, total


def percent(done, total):
    return (done / total * 100) if total else 0


def card_html(icon, title, sub, done, total):
    pct = percent(done, total)
    tag = '<span class="done-tag">✔ Completed</span>' if total and done == total else ""
    return (
        '<div class="card">'
        f'<div class="card-pct">{pct:.0f}%</div>'
        f'<div class="card-icon">{icon}</div>'
        f'<div class="card-title">{escape(title)}{tag}</div>'
        f'<div class="card-sub">{escape(sub)}</div>'
        f'<div class="bar-bg"><div class="bar-fg" style="width:{pct:.1f}%"></div></div>'
        f'<div class="card-sub">{done} of {total} topics completed</div>'
        '</div>'
    )


# ------------------------------------------------------------
# NAVIGATION
# ------------------------------------------------------------
def init_state():
    st.session_state.setdefault("page", "splash")
    st.session_state.setdefault("user", None)
    st.session_state.setdefault("progress", {})
    st.session_state.setdefault("subject", None)
    st.session_state.setdefault("unit", None)


def go(page, subject=None, unit=None):
    st.session_state.page = page
    st.session_state.subject = subject
    st.session_state.unit = unit


def logout():
    st.session_state.user = None
    st.session_state.progress = {}
    go("login")


def toggle(subject, unit, topic, widget_key):
    value = st.session_state[widget_key]
    st.session_state.progress.setdefault(subject, {}).setdefault(unit, {})[topic] = value
    persist()


# ------------------------------------------------------------
# PAGE 1: SPLASH
# ------------------------------------------------------------
def page_splash():
    total_units = sum(len(v) for v in SYLLABUS.values())
    total_topics = sum(count_topics({}, s)[1] for s in SYLLABUS)
    st.markdown(
        '<div class="hero">'
        '<div class="eyebrow">AKTU · Information Technology · 3rd Semester</div>'
        '<div class="hero-title">Topic <span>Atelier</span></div>'
        '<div class="hero-sub">A refined place to track every unit you master</div>'
        '<div class="divider"></div></div>'
        '<div class="creator"><div class="label">Crafted by</div>'
        f'<div class="name">{CREATOR}</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<p style="text-align:center;color:#a8a293;font-size:13px;letter-spacing:1px;">'
        f'{len(SYLLABUS)} Subjects &nbsp;•&nbsp; {total_units} Units &nbsp;•&nbsp; {total_topics} Topics</p>',
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        st.button("Enter the Atelier", type="primary", use_container_width=True,
                  on_click=go, args=("login",), key="enter")


# ------------------------------------------------------------
# PAGE 2: LOGIN / CREATE ACCOUNT
# ------------------------------------------------------------
def page_login():
    st.button("← Back", on_click=go, args=("splash",), key="back_login")
    st.markdown('<div class="crumb">Personal space</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-title">Sign in or create your account</div>', unsafe_allow_html=True)
    st.markdown('<p style="color:#a8a293;font-size:14px;">Your progress is saved under your name and PIN, '
                'so every person who uses this link has their own private tracker.</p>',
                unsafe_allow_html=True)

    with st.form("login_form", clear_on_submit=False):
        name = st.text_input("Your name", placeholder="e.g. Rahul Sharma")
        pin = st.text_input("4-digit PIN", type="password", max_chars=4, placeholder="••••")
        submitted = st.form_submit_button("Continue", type="primary")

    if submitted:
        name, pin = name.strip(), pin.strip()
        if not name:
            st.error("Please enter your name.")
        elif not (pin.isdigit() and len(pin) == 4):
            st.error("PIN must be exactly 4 digits.")
        else:
            db = load_db()
            key = name.lower()
            pin_hash = make_pin_hash(name, pin)
            if key not in db:
                db[key] = {"name": name, "pin": pin_hash, "progress": {}}
                save_db(db)
                st.toast("Account created. Welcome!")
            elif db[key]["pin"] != pin_hash:
                st.error("Wrong PIN for this name.")
                return
            else:
                st.toast("Welcome back!")
            st.session_state.user = name
            st.session_state.progress = db[key]["progress"]
            go("home")
            st.rerun()


# ------------------------------------------------------------
# PAGE 3: DASHBOARD
# ------------------------------------------------------------
def page_home():
    st.button("← Back to sign in", on_click=logout, key="back_home")
    progress = st.session_state.progress

    done_all = total_all = 0
    for s in SYLLABUS:
        d, t = count_topics(progress, s)
        done_all += d
        total_all += t

    st.markdown('<div class="crumb">Dashboard</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">Welcome, {escape(st.session_state.user)}</div>',
                unsafe_allow_html=True)
    st.markdown(card_html("✦", "Overall Progress", "All subjects combined", done_all, total_all),
                unsafe_allow_html=True)

    for i, subject in enumerate(SYLLABUS):
        d, t = count_topics(progress, subject)
        st.markdown(
            card_html(ICONS[i % len(ICONS)], subject,
                      f"{len(SYLLABUS[subject])} units  •  {t} topics", d, t),
            unsafe_allow_html=True,
        )
        st.button("Open subject", key=f"subj_{i}", on_click=go, args=("subject", subject))


# ------------------------------------------------------------
# PAGE 4: UNITS OF ONE SUBJECT
# ------------------------------------------------------------
def page_subject():
    subject = st.session_state.subject
    progress = st.session_state.progress
    st.button("← Back to subjects", on_click=go, args=("home",), key="back_subject")

    st.markdown('<div class="crumb">Subject</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{escape(subject)}</div>', unsafe_allow_html=True)
    d, t = count_topics(progress, subject)
    st.markdown(card_html("❖", "Subject progress", f"{len(SYLLABUS[subject])} units", d, t),
                unsafe_allow_html=True)

    for i, unit in enumerate(SYLLABUS[subject]):
        ud, ut = count_topics(progress, subject, unit)
        st.markdown(card_html(ICONS[i % len(ICONS)], unit,
                              f"{len(SYLLABUS[subject][unit])} topics", ud, ut),
                    unsafe_allow_html=True)
        st.button("Open unit", key=f"unit_{i}", on_click=go, args=("unit", subject, unit))


# ------------------------------------------------------------
# PAGE 5: TOPICS OF ONE UNIT
# ------------------------------------------------------------
def page_unit():
    subject, unit = st.session_state.subject, st.session_state.unit
    progress = st.session_state.progress
    st.button("← Back to units", on_click=go, args=("subject", subject), key="back_unit")

    st.markdown(f'<div class="crumb">{escape(subject)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-title">{escape(unit)}</div>', unsafe_allow_html=True)
    d, t = count_topics(progress, subject, unit)
    st.markdown(card_html("✧", "Unit progress", "Tick each topic once you have mastered it", d, t),
                unsafe_allow_html=True)

    for topic in SYLLABUS[subject][unit]:
        is_done = progress.get(subject, {}).get(unit, {}).get(topic, False)
        key = f"chk|{subject}|{unit}|{topic}"
        st.checkbox(topic, value=is_done, key=key,
                    on_change=toggle, args=(subject, unit, topic, key))


# ------------------------------------------------------------
# ROUTER
# ------------------------------------------------------------
init_state()
PAGES = {
    "splash": page_splash,
    "login": page_login,
    "home": page_home,
    "subject": page_subject,
    "unit": page_unit,
}
if st.session_state.page in ("home", "subject", "unit") and not st.session_state.user:
    st.session_state.page = "login"
PAGES[st.session_state.page]()