"""
Edge-Agri Pro — World-Class Agricultural AI Platform
Streamlit Cloud ready | Gemini API | YOLOv8 | SQLite | 3 Languages
"""
import streamlit as st
import sys, os, datetime, io, base64
sys.path.insert(0, os.path.dirname(__file__))

from PIL import Image
from utils.database import init_db, get_stats, log_farmer_session, log_chat, log_detection, verify_admin
from utils.data_utils import get_weather, DISTRICTS_BD, CROP_CALENDAR, SEASONAL_TIPS

# ── Page config ───────────────────────────────────────────────────
st.set_page_config(
    page_title="Edge-Agri Pro 🌾",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="collapsed",
)
init_db()

# ── Session state ─────────────────────────────────────────────────
for k, v in {
    "page": "landing", "lang": "bn",
    "user_name": "", "user_district": "", "session_id": None,
    "chat_history": [], "last_detection": None,
    "user_tab": "dashboard", "admin_logged_in": False,
    "admin_user": "", "admin_tab": "overview",
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

lang = st.session_state.lang

# ════════════════════════════════════════════════════════════════
# GLOBAL CSS
# ════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hind+Siliguri:wght@300;400;500;600;700&family=Noto+Sans+SC:wght@300;400;500;700&family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

:root {
  --g7:#006a4e; --g5:#16a34a; --g4:#4ade80; --g3:#86efac;
  --red:#f42a41; --gold:#d4a017; --blue:#1565c0;
  --glass:rgba(255,255,255,0.055); --gb:rgba(255,255,255,0.11);
  --bg:#060d07; --bg2:#0c1a0e; --text:rgba(255,255,255,0.88);
  --muted:rgba(255,255,255,0.42);
}
html,body,[class*="css"]{font-family:'Plus Jakarta Sans','Hind Siliguri','Noto Sans SC',sans-serif!important;}
#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDeployButton"],[data-testid="stSidebar"]{display:none!important;}
.main .block-container{padding:0!important;max-width:100%!important;}
.stApp{background:var(--bg);}

/* ── Topbar ── */
.topbar{position:fixed;top:0;left:0;right:0;z-index:9999;
  background:rgba(3,9,4,0.96);backdrop-filter:blur(24px) saturate(180%);
  -webkit-backdrop-filter:blur(24px);height:60px;
  display:flex;align-items:center;justify-content:space-between;
  padding:0 clamp(16px,3vw,36px);
  border-bottom:1px solid rgba(74,222,128,0.16);
  box-shadow:0 4px 30px rgba(0,0,0,0.55);}
.tb-brand{display:flex;align-items:center;gap:11px;}
.tb-logo{width:36px;height:36px;border-radius:10px;
  background:linear-gradient(135deg,#006a4e,#16a34a);
  display:flex;align-items:center;justify-content:center;font-size:18px;
  box-shadow:0 0 18px rgba(74,222,128,0.2);}
.tb-name{color:#fff;font-size:16px;font-weight:800;letter-spacing:-.3px;}
.tb-sub{color:rgba(74,222,128,0.65);font-size:9px;font-weight:700;
  letter-spacing:1.5px;text-transform:uppercase;}
.tb-right{display:flex;align-items:center;gap:8px;}
.u-badge{display:flex;align-items:center;gap:7px;
  background:rgba(0,106,78,0.22);border:1px solid rgba(74,222,128,0.22);
  border-radius:20px;padding:5px 13px;color:#fff;font-size:12px;font-weight:600;}
.u-dot{width:7px;height:7px;background:#4ade80;border-radius:50%;animation:pd 2s infinite;}
@keyframes pd{0%,100%{opacity:1}50%{opacity:.35}}

/* ── Hero ── */
.hero{min-height:100vh;
  background:radial-gradient(ellipse at 12% 22%,rgba(0,106,78,.28) 0%,transparent 50%),
             radial-gradient(ellipse at 88% 78%,rgba(0,106,78,.16) 0%,transparent 50%),
             linear-gradient(160deg,#030a04 0%,#070f08 100%);
  display:flex;flex-direction:column;align-items:center;justify-content:center;
  padding:80px clamp(16px,4vw,60px) 50px;position:relative;overflow:hidden;}
.hero-grid{position:absolute;inset:0;
  background-image:linear-gradient(rgba(74,222,128,.022) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(74,222,128,.022) 1px,transparent 1px);
  background-size:56px 56px;pointer-events:none;}
.eyebrow{display:inline-flex;align-items:center;gap:8px;
  background:rgba(74,222,128,.09);border:1px solid rgba(74,222,128,.22);
  border-radius:20px;padding:6px 18px;margin-bottom:20px;
  font-size:11px;font-weight:800;color:#4ade80;letter-spacing:1.2px;text-transform:uppercase;}
.hero-h1{font-size:clamp(30px,6vw,70px);font-weight:800;line-height:1.05;
  letter-spacing:-2px;color:#fff;text-align:center;margin-bottom:14px;}
.hero-accent{background:linear-gradient(135deg,#4ade80 0%,#22d3ee 45%,#818cf8 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.hero-sub{font-size:clamp(13px,2vw,17px);color:rgba(255,255,255,.45);
  max-width:540px;margin:0 auto 30px;line-height:1.8;text-align:center;}

/* portal cards */
.portal-grid{display:grid;grid-template-columns:1fr 1fr;gap:18px;max-width:660px;width:100%;}
@media(max-width:600px){.portal-grid{grid-template-columns:1fr;}}
.portal-card{background:var(--glass);border:1px solid var(--gb);border-radius:22px;
  padding:32px 24px;text-align:center;backdrop-filter:blur(16px);
  transition:all .3s;position:relative;overflow:hidden;}
.portal-card::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;}
.portal-card.farmer::before{background:linear-gradient(90deg,#006a4e,#4ade80);}
.portal-card.admin::before{background:linear-gradient(90deg,#f42a41,#ff8888);}
.portal-card:hover{transform:translateY(-5px);}
.portal-card.farmer:hover{border-color:rgba(74,222,128,.33);box-shadow:0 24px 56px rgba(0,106,78,.15);}
.portal-card.admin:hover{border-color:rgba(244,42,65,.33);box-shadow:0 24px 56px rgba(244,42,65,.12);}
.p-ico{font-size:44px;margin-bottom:12px;}
.p-title{font-size:18px;font-weight:800;color:#fff;margin-bottom:7px;}
.p-desc{font-size:12px;color:rgba(255,255,255,.45);line-height:1.65;margin-bottom:20px;}

/* stat strip */
.stat-strip{display:flex;gap:18px;justify-content:center;margin-top:48px;flex-wrap:wrap;}
.stat-pill{text-align:center;padding:14px 20px;background:var(--glass);
  border:1px solid var(--gb);border-radius:14px;backdrop-filter:blur(8px);min-width:90px;}
.stat-num{font-size:24px;font-weight:800;color:#4ade80;line-height:1;}
.stat-lbl{font-size:9px;color:rgba(255,255,255,.3);margin-top:4px;
  font-weight:700;text-transform:uppercase;letter-spacing:.6px;}

/* feature badges */
.fbadge{display:inline-flex;align-items:center;gap:6px;
  background:var(--glass);border:1px solid var(--gb);border-radius:12px;
  padding:6px 14px;font-size:12px;font-weight:600;color:rgba(255,255,255,.7);
  backdrop-filter:blur(8px);margin:4px;}

/* auth */
.auth-wrap{min-height:100vh;display:flex;align-items:center;justify-content:center;
  padding:80px 16px 40px;
  background:radial-gradient(ellipse at 40% 30%,rgba(0,106,78,.18) 0%,transparent 60%),
             linear-gradient(160deg,#030a04 0%,#060e07 100%);}
.auth-card{background:rgba(255,255,255,.04);border:1px solid var(--gb);
  border-radius:26px;width:100%;max-width:420px;
  backdrop-filter:blur(20px);overflow:hidden;box-shadow:0 28px 72px rgba(0,0,0,.55);}
.auth-head{padding:30px 30px 24px;text-align:center;border-bottom:1px solid var(--gb);}
.auth-head.farmer{background:linear-gradient(135deg,rgba(0,106,78,.38),rgba(22,163,74,.18));}
.auth-head.admin{background:linear-gradient(135deg,rgba(200,16,46,.38),rgba(154,0,32,.18));}
.auth-ico{width:64px;height:64px;border-radius:16px;margin:0 auto 13px;
  display:flex;align-items:center;justify-content:center;font-size:30px;}
.auth-ico.farmer{background:linear-gradient(135deg,#006a4e,#16a34a);box-shadow:0 8px 28px rgba(0,106,78,.38);}
.auth-ico.admin{background:linear-gradient(135deg,#c8102e,#9a0020);box-shadow:0 8px 28px rgba(200,16,46,.38);}
.auth-title{font-size:20px;font-weight:800;color:#fff;margin-bottom:4px;}
.auth-sub{font-size:12px;color:rgba(255,255,255,.45);}
.auth-body{padding:26px 30px 30px;}

/* app layout */
.toppad{margin-top:60px;}
.user-strip{background:linear-gradient(135deg,rgba(0,35,18,.96),rgba(0,18,9,.98));
  border-bottom:1px solid rgba(74,222,128,.1);padding:16px clamp(16px,3vw,32px);
  display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;}
.u-greet{color:#fff;font-size:clamp(16px,2.5vw,20px);font-weight:800;}
.u-loc{display:inline-flex;align-items:center;gap:5px;
  background:rgba(74,222,128,.09);border:1px solid rgba(74,222,128,.18);
  border-radius:20px;padding:4px 11px;color:#4ade80;font-size:11px;font-weight:700;}

/* tab bar */
.tab-bar{background:rgba(3,8,4,.97);border-bottom:1px solid rgba(74,222,128,.09);
  padding:0 clamp(12px,2vw,28px);display:flex;
  position:sticky;top:60px;z-index:500;backdrop-filter:blur(12px);
  overflow-x:auto;scrollbar-width:none;}
.tab-bar::-webkit-scrollbar{display:none;}
.tab-btn{padding:14px clamp(10px,2vw,20px);font-size:clamp(11px,1.5vw,13px);
  font-weight:700;color:rgba(255,255,255,.38);border-bottom:2px solid transparent;
  cursor:pointer;transition:all .2s;white-space:nowrap;
  display:flex;align-items:center;gap:6px;
  background:transparent;border-top:none;border-left:none;border-right:none;font-family:inherit;}
.tab-btn:hover{color:rgba(255,255,255,.72);}
.tab-btn.active{color:#4ade80;border-bottom-color:#4ade80;}

/* content */
.content{padding:clamp(16px,2.5vw,28px) clamp(16px,3vw,32px);max-width:1300px;margin:0 auto;}

/* KPI grid */
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:24px;}
@media(max-width:900px){.kpi-grid{grid-template-columns:repeat(2,1fr);}}
@media(max-width:480px){.kpi-grid{grid-template-columns:1fr 1fr;}}
.kpi-card{background:var(--glass);border:1px solid var(--gb);border-radius:18px;
  padding:20px 18px;position:relative;overflow:hidden;transition:all .2s;}
.kpi-card:hover{border-color:rgba(255,255,255,.16);transform:translateY(-2px);}
.kpi-card::after{content:'';position:absolute;bottom:0;left:0;right:0;height:2px;}
.kpi-green::after{background:linear-gradient(90deg,#006a4e,#4ade80);}
.kpi-red::after{background:linear-gradient(90deg,#f42a41,#ff9090);}
.kpi-gold::after{background:linear-gradient(90deg,#b45309,#d4a017);}
.kpi-blue::after{background:linear-gradient(90deg,#1e40af,#60a5fa);}
.kpi-ico{font-size:24px;margin-bottom:9px;}
.kpi-val{font-size:28px;font-weight:800;color:#fff;line-height:1;margin-bottom:4px;}
.kpi-lbl{font-size:10px;color:rgba(255,255,255,.35);font-weight:700;
  text-transform:uppercase;letter-spacing:.5px;}
.kpi-trend{font-size:10px;margin-top:7px;font-weight:700;}
.t-up{color:#4ade80;} .t-stb{color:rgba(255,255,255,.22);}

/* Section titles */
.stitle{font-size:15px;font-weight:800;color:#fff;margin-bottom:13px;
  display:flex;align-items:center;gap:7px;}
.ssub{font-size:11px;color:rgba(255,255,255,.3);margin-left:6px;font-weight:500;}

/* tri stripe */
.tri{height:3px;background:linear-gradient(90deg,
  #006a4e 0%,#006a4e 30%,#f42a41 30%,#f42a41 45%,
  #de2910 55%,#de2910 70%,#ffde00 70%,#ffde00 85%,
  #1565c0 85%,#1565c0 100%);border-radius:2px;margin:14px 0;}

/* weather */
.weather-card{background:linear-gradient(135deg,rgba(21,101,192,.22),rgba(30,64,175,.12));
  border:1px solid rgba(96,165,250,.18);border-radius:18px;padding:20px;
  display:flex;align-items:center;gap:16px;flex-wrap:wrap;}
.w-temp{font-size:42px;font-weight:800;color:#fff;line-height:1;}
.w-ico{font-size:48px;}
.w-row{display:flex;gap:14px;margin-top:8px;flex-wrap:wrap;}
.w-stat{font-size:11px;color:rgba(255,255,255,.4);}
.w-stat strong{color:rgba(96,165,250,.9);font-size:13px;display:block;}

/* feat cards */
.feat-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;}
@media(max-width:700px){.feat-grid{grid-template-columns:1fr 1fr;}}
@media(max-width:450px){.feat-grid{grid-template-columns:1fr;}}
.feat-card{background:var(--glass);border:1px solid var(--gb);border-radius:16px;
  padding:20px;cursor:pointer;transition:all .25s;position:relative;}
.feat-card:hover{border-color:rgba(74,222,128,.28);background:rgba(74,222,128,.04);
  transform:translateY(-3px);box-shadow:0 14px 40px rgba(0,0,0,.3);}
.fc-ico{font-size:34px;margin-bottom:10px;}
.fc-title{font-size:14px;font-weight:800;color:#fff;margin-bottom:4px;}
.fc-desc{font-size:11px;color:rgba(255,255,255,.38);line-height:1.6;}

/* tip card */
.tip-card{background:var(--glass);border:1px solid var(--gb);
  border-left:3px solid #006a4e;border-radius:12px;padding:14px 16px;margin-bottom:9px;}
.tip-title{font-size:12px;font-weight:700;color:#fff;margin-bottom:3px;}
.tip-body{font-size:11px;color:rgba(255,255,255,.42);line-height:1.65;}

/* market */
.mkt-row{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:10px;
  background:var(--glass);border:1px solid var(--gb);border-radius:11px;
  padding:12px 16px;margin-bottom:7px;align-items:center;}
.m-crop{font-size:13px;font-weight:700;color:#fff;}
.m-unit{font-size:10px;color:rgba(255,255,255,.32);}
.m-price{font-size:16px;font-weight:800;color:#4ade80;}
.m-chg{font-size:11px;font-weight:700;}
.c-up{color:#4ade80;} .c-dn{color:#f87171;} .c-flat{color:rgba(255,255,255,.28);}

/* cal */
.cal-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:7px;}
@media(max-width:600px){.cal-grid{grid-template-columns:repeat(4,1fr);}}
.cal-m{background:var(--glass);border:1px solid var(--gb);border-radius:11px;
  padding:10px 6px;text-align:center;transition:all .2s;}
.cal-m.now{background:rgba(74,222,128,.08);border-color:rgba(74,222,128,.28);}
.cal-m.boro{border-top:3px solid #f59e0b;}
.cal-m.aman{border-top:3px solid #4ade80;}
.cal-m.aus{border-top:3px solid #22d3ee;}
.cal-mn{font-size:11px;font-weight:700;color:rgba(255,255,255,.5);}
.cal-sn{font-size:9px;margin-top:3px;font-weight:700;}

/* chat */
.chat-shell{background:rgba(255,255,255,.02);border:1px solid var(--gb);
  border-radius:18px;overflow:hidden;}
.chat-head{background:rgba(0,106,78,.16);border-bottom:1px solid rgba(74,222,128,.09);
  padding:13px 16px;display:flex;align-items:center;gap:10px;}
.bot-av{width:36px;height:36px;border-radius:10px;
  background:linear-gradient(135deg,#006a4e,#16a34a);
  display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0;}
.bot-name{font-size:13px;font-weight:800;color:#fff;}
.bot-st{font-size:10px;color:#4ade80;}
.chat-msgs{padding:16px;height:clamp(300px,45vh,440px);overflow-y:auto;
  display:flex;flex-direction:column;gap:10px;scroll-behavior:smooth;}
.chat-msgs::-webkit-scrollbar{width:3px;}
.chat-msgs::-webkit-scrollbar-thumb{background:rgba(74,222,128,.15);border-radius:2px;}
.msg-row{display:flex;align-items:flex-end;gap:7px;}
.msg-row.usr{flex-direction:row-reverse;}
.msg-av{width:28px;height:28px;border-radius:8px;
  display:flex;align-items:center;justify-content:center;font-size:13px;flex-shrink:0;}
.av-bot{background:linear-gradient(135deg,#006a4e,#16a34a);}
.av-usr{background:linear-gradient(135deg,#1e40af,#3b82f6);}
.msg-bub{max-width:76%;padding:10px 14px;border-radius:16px;font-size:13px;line-height:1.75;}
.bub-bot{background:rgba(255,255,255,.055);border:1px solid rgba(255,255,255,.08);
  color:rgba(255,255,255,.82);border-radius:4px 16px 16px 16px;}
.bub-usr{background:linear-gradient(135deg,#006a4e,#16a34a);color:#fff;
  border-radius:16px 16px 4px 16px;box-shadow:0 4px 14px rgba(0,106,78,.28);}
.src-tag{display:inline-flex;align-items:center;gap:4px;
  background:rgba(74,222,128,.09);border:1px solid rgba(74,222,128,.18);
  border-radius:7px;padding:2px 8px;font-size:9px;color:#4ade80;
  font-weight:700;margin-top:6px;}

/* detect */
.upload-zone{border:2px dashed rgba(74,222,128,.2);border-radius:18px;padding:40px 24px;
  text-align:center;background:rgba(74,222,128,.022);transition:all .2s;
  min-height:240px;display:flex;flex-direction:column;align-items:center;justify-content:center;}
.upload-zone:hover{border-color:rgba(74,222,128,.42);background:rgba(74,222,128,.045);}
.result-card{border-radius:18px;padding:24px;margin-bottom:14px;}
.rc-healthy{background:linear-gradient(135deg,rgba(22,163,74,.13),rgba(74,222,128,.05));
  border:1px solid rgba(74,222,128,.2);}
.rc-warn{background:linear-gradient(135deg,rgba(234,179,8,.13),rgba(251,191,36,.05));
  border:1px solid rgba(251,191,36,.2);}
.rc-danger{background:linear-gradient(135deg,rgba(244,42,65,.13),rgba(239,68,68,.05));
  border:1px solid rgba(239,68,68,.2);}
.rc-critical{background:linear-gradient(135deg,rgba(127,0,0,.2),rgba(244,42,65,.08));
  border:1px solid rgba(244,42,65,.3);}
.r-head{font-size:17px;font-weight:800;color:#fff;margin-bottom:5px;}
.r-sub{font-size:12px;color:rgba(255,255,255,.4);margin-bottom:14px;}
.badge-row{display:flex;gap:7px;flex-wrap:wrap;margin-bottom:16px;}
.badge{display:inline-flex;align-items:center;gap:4px;border-radius:20px;
  padding:4px 12px;font-size:11px;font-weight:700;}
.b-g{background:rgba(74,222,128,.12);color:#4ade80;}
.b-y{background:rgba(251,191,36,.12);color:#fbbf24;}
.b-r{background:rgba(239,68,68,.12);color:#f87171;}
.b-b{background:rgba(96,165,250,.12);color:#60a5fa;}
.b-p{background:rgba(167,139,250,.12);color:#a78bfa;}

/* helpline */
.helpline{background:linear-gradient(135deg,rgba(0,106,78,.13),rgba(22,163,74,.06));
  border:1px solid rgba(74,222,128,.13);border-radius:14px;
  padding:16px 20px;display:flex;align-items:center;gap:14px;margin-top:18px;}
.hl-num{font-size:26px;font-weight:900;color:#4ade80;letter-spacing:-1px;}

/* admin */
.admin-banner{background:linear-gradient(135deg,#090808,#120003,#090403);
  border-bottom:1px solid rgba(244,42,65,.16);padding:20px clamp(16px,3vw,32px);
  display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;}
.adm-kpi{background:var(--glass);border:1px solid var(--gb);border-radius:14px;
  padding:16px;text-align:center;}
.adm-kpi-val{font-size:26px;font-weight:800;line-height:1;}
.adm-kpi-lbl{font-size:9px;color:rgba(255,255,255,.28);margin-top:4px;
  font-weight:700;text-transform:uppercase;letter-spacing:.5px;}

/* Streamlit widget overrides */
.stTextInput>div>div>input{
  background:rgba(255,255,255,.055)!important;border:1px solid var(--gb)!important;
  border-radius:11px!important;color:#fff!important;font-size:13px!important;padding:10px 14px!important;}
.stTextInput>div>div>input:focus{border-color:rgba(74,222,128,.38)!important;
  box-shadow:0 0 0 3px rgba(74,222,128,.07)!important;outline:none!important;}
.stTextInput>div>div>input::placeholder{color:rgba(255,255,255,.2)!important;}
.stTextArea textarea{background:rgba(255,255,255,.055)!important;border:1px solid var(--gb)!important;
  border-radius:11px!important;color:#fff!important;font-size:13px!important;}
.stTextArea textarea:focus{border-color:rgba(74,222,128,.38)!important;
  box-shadow:0 0 0 3px rgba(74,222,128,.07)!important;outline:none!important;}
.stButton>button{border-radius:11px!important;font-weight:700!important;
  font-size:13px!important;transition:all .2s!important;font-family:inherit!important;
  padding:10px 18px!important;}
.stButton>button[kind="primary"]{
  background:linear-gradient(135deg,#006a4e,#16a34a)!important;
  border:none!important;color:#fff!important;box-shadow:0 4px 18px rgba(0,106,78,.26)!important;}
.stButton>button[kind="primary"]:hover{transform:translateY(-2px)!important;
  box-shadow:0 8px 26px rgba(0,106,78,.38)!important;}
.stButton>button:not([kind="primary"]){background:rgba(255,255,255,.055)!important;
  border:1px solid var(--gb)!important;color:rgba(255,255,255,.62)!important;}
.stButton>button:not([kind="primary"]):hover{background:rgba(255,255,255,.09)!important;color:#fff!important;}
.stSelectbox>div>div{background:rgba(255,255,255,.055)!important;
  border:1px solid var(--gb)!important;border-radius:11px!important;color:#fff!important;}
.stRadio>div>label{color:rgba(255,255,255,.62)!important;font-size:12px!important;}
div[data-testid="stForm"]{border:none!important;padding:0!important;}
.stTabs [data-baseweb="tab-list"]{background:rgba(255,255,255,.03)!important;
  border-radius:11px!important;padding:3px!important;gap:3px!important;}
.stTabs [data-baseweb="tab"]{color:rgba(255,255,255,.4)!important;
  border-radius:8px!important;font-weight:700!important;font-size:12px!important;}
.stTabs [aria-selected="true"]{background:rgba(74,222,128,.12)!important;color:#4ade80!important;}
.stDataFrame{border-radius:12px!important;overflow:hidden!important;}
.stAlert>div{border-radius:12px!important;}
::-webkit-scrollbar{width:4px;height:4px;}
::-webkit-scrollbar-thumb{background:rgba(255,255,255,.08);border-radius:3px;}
@keyframes fade-in{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
.ani{animation:fade-in .4s ease forwards;}

/* Mobile responsive extras */
@media(max-width:600px){
  .mkt-row{grid-template-columns:1fr 1fr;}.mkt-row .m-unit{display:none;}
  .portal-grid{gap:12px;}.portal-card{padding:22px 18px;}
  .hero-h1{letter-spacing:-1px;}
}
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# HELPERS
# ════════════════════════════════════════════════════════════════
def go(page):
    st.session_state.page = page
    st.rerun()

def switch_lang(l):
    st.session_state.lang = l
    st.rerun()

def topbar_html(name="", is_admin=False):
    badge = ""
    if name:
        icon = "🔐" if is_admin else "👨‍🌾"
        badge = f'<div class="u-badge"><div class="u-dot"></div>{icon} {name}</div>'
    return f"""<div class="topbar">
      <div class="tb-brand">
        <div class="tb-logo">🌾</div>
        <div><div class="tb-name">Edge-Agri Pro</div><div class="tb-sub">Agricultural AI</div></div>
      </div>
      <div class="tb-right">{badge}</div>
    </div>"""

def voice_html(lang_code="bn-BD"):
    s = {"bn-BD":"মাইক চালু করুন","zh-CN":"开始录音","en-US":"Start Recording"}.get(lang_code,"Start")
    spk = {"bn-BD":"কথা বলুন...","zh-CN":"请说话...","en-US":"Speak now..."}.get(lang_code,"")
    use = {"bn-BD":"এই টেক্সট ব্যবহার করুন","zh-CN":"使用此文本","en-US":"Use This Text"}.get(lang_code,"")
    return f"""<div style="display:flex;flex-direction:column;gap:10px;margin-top:8px;">
<button id="mb" onclick="tM()" style="background:linear-gradient(135deg,#006a4e,#16a34a);color:#fff;border:none;border-radius:11px;padding:11px 20px;font-size:12px;font-weight:700;cursor:pointer;display:flex;align-items:center;gap:7px;font-family:inherit;width:fit-content;">🎤 <span id="bt">{s}</span></button>
<div id="wv" style="display:none;height:36px;background:rgba(74,222,128,.08);border-radius:9px;border:1px solid rgba(74,222,128,.2);overflow:hidden;"><div id="wb" style="display:flex;align-items:center;gap:2px;padding:3px 8px;height:100%;"></div></div>
<div id="tr" style="background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.09);border-radius:11px;padding:11px;font-size:12px;color:rgba(255,255,255,.6);min-height:44px;font-family:inherit;line-height:1.6;">{spk}</div>
<button id="ub" onclick="uT()" disabled style="background:rgba(255,255,255,.06);color:rgba(255,255,255,.25);border:1px solid rgba(255,255,255,.09);border-radius:9px;padding:9px;font-size:11px;font-weight:700;cursor:pointer;font-family:inherit;">✓ {use}</button>
</div>
<script>
let r=null,rec=false,ft='',wi=null;
function sW(){{document.getElementById('wv').style.display='block';wi=setInterval(()=>{{document.getElementById('wb').innerHTML=Array.from({{length:16}},()=>`<div style="width:3px;height:${{Math.random()*26+5}}px;background:rgba(74,222,128,.75);border-radius:2px;transition:height .15s;"></div>`).join('');;}},150);}}
function eW(){{clearInterval(wi);document.getElementById('wv').style.display='none';}}
function tM(){{if(rec){{r&&r.stop();return;}}const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR){{document.getElementById('tr').innerText='Use Chrome browser for voice.';return;}}r=new SR();r.lang='{lang_code}';r.continuous=true;r.interimResults=true;r.onstart=()=>{{rec=true;document.getElementById('bt').innerText='⏹ Stop';document.getElementById('mb').style.background='linear-gradient(135deg,#f42a41,#c8102e)';sW();}};r.onresult=(e)=>{{let it='';for(let i=e.resultIndex;i<e.results.length;i++){{if(e.results[i].isFinal)ft+=e.results[i][0].transcript;else it+=e.results[i][0].transcript;}}document.getElementById('tr').innerText=(ft+it)||'...';if(ft){{document.getElementById('ub').disabled=false;document.getElementById('ub').style.background='linear-gradient(135deg,#006a4e,#16a34a)';document.getElementById('ub').style.color='#fff';}}}};r.onend=()=>{{rec=false;document.getElementById('bt').innerText='🎤 {s}';document.getElementById('mb').style.background='linear-gradient(135deg,#006a4e,#16a34a)';eW();}};r.start();}}
function uT(){{const txt=document.getElementById('tr').innerText;const u=new URL(window.parent.location);u.searchParams.set('vt',encodeURIComponent(txt));window.parent.history.replaceState(null,'',u);document.getElementById('tr').style.border='1px solid rgba(74,222,128,.4)';}}
</script>"""

# ════════════════════════════════════════════════════════════════
# PAGE: LANDING
# ════════════════════════════════════════════════════════════════
if st.session_state.page == "landing":
    st.markdown(topbar_html(), unsafe_allow_html=True)

    # Lang switcher row
    lc = st.columns([1,1,1,8])
    with lc[0]:
        if st.button("🇧🇩 বাংলা", key="lb"): switch_lang("bn")
    with lc[1]:
        if st.button("🇨🇳 中文", key="lz"): switch_lang("zh")
    with lc[2]:
        if st.button("🇬🇧 EN", key="le"): switch_lang("en")

    H = {
        "bn": ("কৃষি AI বিপ্লব", "আপনার মাঠে — আপনার ভাষায়",
               "বাংলাদেশের কৃষকদের জন্য সর্বপ্রথম AI-চালিত কৃষি পরামর্শ সিস্টেম। "
               "Gemini AI, YOLOv8 রোগ শনাক্তকরণ, বাজার মূল্য — তিনটি ভাষায়।"),
        "zh": ("农业AI革命", "在您的田间——用您的语言",
               "孟加拉国首个AI驱动的农业咨询系统。Gemini AI、YOLOv8病害检测、市场价格——三种语言。"),
        "en": ("Agricultural AI Revolution", "In Your Field — In Your Language",
               "Bangladesh's first AI-powered agricultural advisory system. "
               "Gemini AI chatbot, YOLOv8 disease detection, market prices — in 3 languages."),
    }
    EY = {"bn":"🏆 বাংলাদেশের #১ কৃষি AI","zh":"🏆 孟加拉国 #1 农业AI","en":"🏆 Bangladesh's #1 Agricultural AI"}
    BG = {
        "bn":["🤖 Gemini AI চ্যাটবট","🌿 YOLOv8 রোগ শনাক্তকরণ","🎤 ভয়েস ইনপুট","📸 ছবি বিশ্লেষণ","📊 বাজার মূল্য","🗓️ ফসল ক্যালেন্ডার","🌤️ আবহাওয়া","📶 অফলাইন সক্ষম"],
        "zh":["🤖 Gemini AI聊天","🌿 YOLOv8病害检测","🎤 语音输入","📸 图像分析","📊 市场价格","🗓️ 作物日历","🌤️ 天气","📶 离线可用"],
        "en":["🤖 Gemini AI Chatbot","🌿 YOLOv8 Disease Detection","🎤 Voice Input","📸 Image Analysis","📊 Market Prices","🗓️ Crop Calendar","🌤️ Weather","📶 Offline Capable"],
    }
    PD = {
        "bn":("👨‍🌾 কৃষক পোর্টাল","AI চ্যাটবট · রোগ শনাক্ত · বাজার দর · আবহাওয়া","👨‍🌾 প্রবেশ করুন",
              "🔐 অ্যাডমিন পোর্টাল","ডেটা এন্ট্রি · ব্যবহারকারী পর্যবেক্ষণ · বাজার আপডেট","🔐 অ্যাডমিন লগইন"),
        "zh":("👨‍🌾 农民门户","AI聊天·病害检测·市场价格·天气","👨‍🌾 进入",
              "🔐 管理员门户","数据录入·用户监控·市场更新","🔐 管理员登录"),
        "en":("👨‍🌾 Farmer Portal","AI Chat · Disease Detect · Market Prices · Weather","👨‍🌾 Enter",
              "🔐 Admin Portal","Data Entry · User Monitoring · Market Updates","🔐 Admin Login"),
    }
    h1,h2,h3 = H.get(lang,H["en"])
    ft,fd,fb,at,ad,ab = PD.get(lang,PD["en"])
    badges = "".join(f'<span class="fbadge">{b}</span>' for b in BG.get(lang,BG["en"]))
    stats = get_stats()
    SL = {"bn":["চ্যাট","শনাক্তকরণ","কৃষক","জ্ঞানভাণ্ডার"],
          "zh":["聊天","检测","农民","知识库"],
          "en":["Chats","Detections","Farmers","KB Entries"]}
    sl = SL.get(lang,SL["en"])

    st.markdown(f"""
    <div class="hero">
      <div class="hero-grid"></div>
      <div style="text-align:center;position:relative;z-index:1;max-width:800px;width:100%;" class="ani">
        <div class="eyebrow">{EY.get(lang)}</div>
        <h1 class="hero-h1"><span class="hero-accent">{h1}</span></h1>
        <h2 style="font-size:clamp(14px,2.5vw,22px);font-weight:400;color:rgba(255,255,255,.38);margin:0 0 12px;">{h2}</h2>
        <p class="hero-sub">{h3}</p>
        <div style="margin-bottom:28px;line-height:2;">{badges}</div>
        <div style="display:flex;gap:12px;justify-content:center;margin-bottom:6px;font-size:26px;">🇧🇩🇨🇳🇬🇧</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1,2.4,1])
    with col:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f'<div class="portal-card farmer"><div class="p-ico">👨‍🌾</div><div class="p-title">{ft}</div><div class="p-desc">{fd}</div></div>', unsafe_allow_html=True)
            if st.button(fb, key="gf", use_container_width=True, type="primary"):
                go("user_login")
        with c2:
            st.markdown(f'<div class="portal-card admin"><div class="p-ico">🔐</div><div class="p-title">{at}</div><div class="p-desc">{ad}</div></div>', unsafe_allow_html=True)
            if st.button(ab, key="ga", use_container_width=True):
                go("admin_login")

    st.markdown(f"""
    <div class="stat-strip ani">
      <div class="stat-pill"><div class="stat-num">{stats['total_chats']}</div><div class="stat-lbl">{sl[0]}</div></div>
      <div class="stat-pill"><div class="stat-num">{stats['total_detections']}</div><div class="stat-lbl">{sl[1]}</div></div>
      <div class="stat-pill"><div class="stat-num">{stats['total_farmers']}</div><div class="stat-lbl">{sl[2]}</div></div>
      <div class="stat-pill"><div class="stat-num">{stats['kb_count']}</div><div class="stat-lbl">{sl[3]}</div></div>
    </div>
    <div style="text-align:center;color:rgba(255,255,255,.12);font-size:10px;padding:20px 16px;letter-spacing:1px;">
      EDGE-AGRI PRO &nbsp;·&nbsp; GEMINI AI &nbsp;·&nbsp; YOLOV8 &nbsp;·&nbsp; BRRI KNOWLEDGE BASE &nbsp;·&nbsp; STREAMLIT CLOUD
    </div>
    """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# PAGE: USER LOGIN
# ════════════════════════════════════════════════════════════════
elif st.session_state.page == "user_login":
    st.markdown(topbar_html(), unsafe_allow_html=True)
    lc = st.columns([1,1,1,6])
    with lc[0]:
        if st.button("🇧🇩", key="lb2"): switch_lang("bn")
    with lc[1]:
        if st.button("🇨🇳", key="lz2"): switch_lang("zh")
    with lc[2]:
        if st.button("🇬🇧", key="le2"): switch_lang("en")
    with lc[3]:
        if st.button("← " + {"bn":"ফিরে যান","zh":"返回","en":"Back"}.get(lang), key="back"): go("landing")

    L = {
        "bn": ("👨‍🌾 কৃষক পোর্টাল","তথ্য দিন, পাসওয়ার্ড লাগবে না","আপনার নাম *","জেলা নির্বাচন করুন *","প্রবেশ করুন →"),
        "zh": ("👨‍🌾 农民门户","输入信息，无需密码","您的姓名 *","选择地区 *","进入 →"),
        "en": ("👨‍🌾 Farmer Portal","No password needed","Your Name *","Select District *","Enter →"),
    }
    tl,ts,tn,td,tbtn = L.get(lang,L["en"])
    dists = DISTRICTS_BD.get(lang, DISTRICTS_BD["en"])

    st.markdown("<br>", unsafe_allow_html=True)
    _, col, _ = st.columns([1,1.1,1])
    with col:
        st.markdown(f"""
        <div class="auth-card ani">
          <div class="auth-head farmer">
            <div class="auth-ico farmer">🌾</div>
            <div class="auth-title">{tl}</div>
            <div class="auth-sub">{ts}</div>
          </div>
          <div class="auth-body"></div>
        </div>""", unsafe_allow_html=True)

        with st.form("ulf"):
            name = st.text_input(tn, placeholder={"bn":"যেমন: রহিম উদ্দিন","zh":"例如：张三","en":"e.g. Rahman Mia"}.get(lang))
            dist = st.selectbox(td, dists)
            if st.form_submit_button(tbtn, use_container_width=True, type="primary"):
                if name.strip():
                    st.session_state.user_name = name.strip()
                    st.session_state.user_district = dist
                    st.session_state.chat_history = []
                    st.session_state.last_detection = None
                    st.session_state.session_id = log_farmer_session(name.strip(), dist, lang)
                    go("user_home")
                else:
                    st.error({"bn":"নাম লিখুন","zh":"请输入姓名","en":"Please enter your name"}.get(lang))

# ════════════════════════════════════════════════════════════════
# PAGE: USER HOME
# ════════════════════════════════════════════════════════════════
elif st.session_state.page == "user_home":
    from utils.gemini_engine import chat_with_gemini, QUICK_QUESTIONS
    from utils.yolo_detector import detect_disease, SEVERITY_LABELS
    from utils.database import get_market_prices, search_kb

    uname = st.session_state.user_name
    udist = st.session_state.user_district
    sid   = st.session_state.session_id
    atab  = st.session_state.user_tab

    TL = {
        "bn": {"dashboard":"🏠 হোম","chat":"💬 চ্যাটবট","detect":"🔬 রোগ শনাক্তকরণ","market":"📊 বাজার মূল্য","calendar":"🗓️ ফসল ক্যালেন্ডার"},
        "zh": {"dashboard":"🏠 主页","chat":"💬 聊天机器人","detect":"🔬 病害检测","market":"📊 市场价格","calendar":"🗓️ 作物日历"},
        "en": {"dashboard":"🏠 Home","chat":"💬 Chatbot","detect":"🔬 Disease Detect","market":"📊 Market","calendar":"🗓️ Calendar"},
    }
    tabs = TL.get(lang, TL["en"])

    st.markdown(topbar_html(name=uname), unsafe_allow_html=True)

    # Nav buttons (hidden behind tab bar)
    nb = st.columns([1,1,1,1,1,1,1,1,1])
    for i, (k,v) in enumerate(tabs.items()):
        with nb[i]:
            if st.button(v, key=f"tb_{k}"):
                st.session_state.user_tab = k; st.rerun()
    with nb[5]:
        if st.button("🇧🇩", key="ub"): switch_lang("bn")
    with nb[6]:
        if st.button("🇨🇳", key="uz"): switch_lang("zh")
    with nb[7]:
        if st.button("🇬🇧", key="ue"): switch_lang("en")
    with nb[8]:
        if st.button({"bn":"🚪","zh":"🚪","en":"🚪"}.get(lang,"🚪"), key="ulo"):
            st.session_state.user_name = ""; go("landing")

    gw = {"bn":"স্বাগতম","zh":"欢迎","en":"Welcome"}.get(lang)
    today_str = datetime.datetime.now().strftime("%d %b %Y")
    tab_html = "".join(
        f'<button class="tab-btn{" active" if k==atab else ""}" '
        f'onclick="document.querySelectorAll(\'[data-testid=stButton] button\')[{i}].click()">{v}</button>'
        for i,(k,v) in enumerate(tabs.items())
    )
    st.markdown(f"""
    <div class="toppad">
      <div class="user-strip">
        <div>
          <div class="u-greet">{gw}, {uname} 👋</div>
          <div style="margin-top:6px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <span class="u-loc">📍 {udist}</span>
            <span style="color:rgba(255,255,255,.25);font-size:11px;">{today_str}</span>
          </div>
        </div>
        <div style="color:rgba(255,255,255,.2);font-size:10px;text-align:right;">Edge-Agri Pro<br>Gemini · YOLOv8</div>
      </div>
      <div class="tab-bar">{tab_html}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="content">', unsafe_allow_html=True)

    # ══ DASHBOARD ══════════════════════════════════════════════
    if atab == "dashboard":
        stats   = get_stats()
        weather = get_weather(udist)
        nm      = datetime.datetime.now().strftime("%b")
        cal     = CROP_CALENDAR.get(lang, CROP_CALENDAR["en"])
        sname, skey, sico = cal.get(nm, ("","aman","🌾"))
        KL = {"bn":["আজকের চ্যাট","মোট শনাক্তকরণ","কৃষক","জ্ঞানভাণ্ডার"],
              "zh":["今日聊天","总检测","农民","知识库"],
              "en":["Today's Chats","Detections","Farmers","KB Entries"]}
        kl = KL.get(lang,KL["en"])

        st.markdown(f"""
        <div class="kpi-grid">
          <div class="kpi-card kpi-green"><div class="kpi-ico">💬</div>
            <div class="kpi-val">{stats['today_chats']}</div><div class="kpi-lbl">{kl[0]}</div>
            <div class="kpi-trend t-up">↑ {stats['total_chats']} total</div></div>
          <div class="kpi-card kpi-gold"><div class="kpi-ico">🔬</div>
            <div class="kpi-val">{stats['total_detections']}</div><div class="kpi-lbl">{kl[1]}</div>
            <div class="kpi-trend t-up">YOLOv8 + Gemini</div></div>
          <div class="kpi-card kpi-red"><div class="kpi-ico">👨‍🌾</div>
            <div class="kpi-val">{stats['total_farmers']}</div><div class="kpi-lbl">{kl[2]}</div>
            <div class="kpi-trend t-up">↑ {stats['today_farmers']} today</div></div>
          <div class="kpi-card kpi-blue"><div class="kpi-ico">📚</div>
            <div class="kpi-val">{stats['kb_count']}</div><div class="kpi-lbl">{kl[3]}</div>
            <div class="kpi-trend t-stb">BRRI 2024</div></div>
        </div>
        """, unsafe_allow_html=True)

        cw, cs = st.columns([3, 2])
        with cw:
            wt  = {"bn":"আবহাওয়া","zh":"天气","en":"Weather"}.get(lang)
            fl  = {"bn":"আর্দ্রতা","zh":"湿度","en":"Humidity"}.get(lang)
            wl  = {"bn":"বায়ু","zh":"风速","en":"Wind"}.get(lang)
            uvl = {"bn":"UV","zh":"UV","en":"UV"}.get(lang)
            rl  = {"bn":"বৃষ্টির সম্ভাবনা","zh":"降雨概率","en":"Rain chance"}.get(lang)
            fl2 = {"bn":"অনুভূত","zh":"体感","en":"Feels"}.get(lang)
            st.markdown(f"""
            <div class="stitle">🌤️ {wt} — {udist}</div>
            <div class="weather-card">
              <div class="w-ico">{weather['i']}</div>
              <div>
                <div class="w-temp">{weather['t']}°C</div>
                <div style="color:rgba(255,255,255,.35);font-size:12px;">{fl2} {weather['f']}°C · {weather['c']}</div>
                <div class="w-row">
                  <div class="w-stat"><strong>{weather['h']}%</strong>{fl}</div>
                  <div class="w-stat"><strong>{weather['w']} km/h</strong>{wl}</div>
                  <div class="w-stat"><strong>UV {weather['uv']}</strong>{uvl}</div>
                  <div class="w-stat"><strong>{weather['rain']}%</strong>{rl}</div>
                </div>
              </div>
            </div>
            """, unsafe_allow_html=True)

        with cs:
            se_l = {"bn":"চলতি মৌসুম","zh":"当前季节","en":"Current Season"}.get(lang)
            cc_map = {"boro":"rc-danger","aman":"rc-healthy","aus":"rc-warn"}
            st.markdown(f"""
            <div class="stitle">🌾 {se_l}</div>
            <div class="result-card {cc_map.get(skey,'rc-healthy')}" style="text-align:center;padding:26px;">
              <div style="font-size:46px;margin-bottom:9px;">{sico}</div>
              <div class="r-head">{sname}</div>
              <div style="color:rgba(255,255,255,.38);font-size:12px;">{nm} Season</div>
            </div>
            """, unsafe_allow_html=True)

        # Seasonal tips
        tl_l = {"bn":"মৌসুমি পরামর্শ","zh":"季节性建议","en":"Seasonal Tips"}.get(lang)
        st.markdown(f"<br><div class='stitle'>💡 {tl_l}</div>", unsafe_allow_html=True)
        tips = SEASONAL_TIPS.get(lang, SEASONAL_TIPS["en"]).get(skey, [])
        for title, body in tips:
            st.markdown(f'<div class="tip-card"><div class="tip-title">{title}</div><div class="tip-body">{body}</div></div>', unsafe_allow_html=True)

        # Quick access
        qa_l = {"bn":"দ্রুত অ্যাক্সেস","zh":"快速访问","en":"Quick Access"}.get(lang)
        st.markdown(f"<br><div class='stitle'>⚡ {qa_l}</div>", unsafe_allow_html=True)
        FD = {
            "bn":[("💬","AI চ্যাটবট","Gemini AI দিয়ে কৃষি পরামর্শ নিন","chat"),
                  ("🔬","রোগ শনাক্তকরণ","YOLOv8 দিয়ে ফসলের রোগ চিনুন","detect"),
                  ("📊","বাজার মূল্য","আজকের ধান ও সবজির দাম দেখুন","market")],
            "zh":[("💬","AI聊天机器人","通过Gemini AI获取农业建议","chat"),
                  ("🔬","病害检测","使用YOLOv8识别作物病害","detect"),
                  ("📊","市场价格","查看今日农产品价格","market")],
            "en":[("💬","AI Chatbot","Get agricultural advice with Gemini AI","chat"),
                  ("🔬","Disease Detection","Identify crop diseases with YOLOv8","detect"),
                  ("📊","Market Prices","Check today's crop prices","market")],
        }
        gc1,gc2,gc3 = st.columns(3)
        for col,(ico,title,desc,tk) in zip([gc1,gc2,gc3], FD.get(lang,FD["en"])):
            with col:
                st.markdown(f'<div class="feat-card"><div class="fc-ico">{ico}</div><div class="fc-title">{title}</div><div class="fc-desc">{desc}</div></div>', unsafe_allow_html=True)
                if st.button(f"→ {title}", key=f"go_{tk}", use_container_width=True):
                    st.session_state.user_tab = tk; st.rerun()

        # Helpline
        hl_l = {"bn":"কৃষি হেল্পলাইন","zh":"农业热线","en":"Agricultural Helpline"}.get(lang)
        hl_h = {"bn":"সোম–শুক্র | সকাল ৮টা–বিকাল ৫টা | বিনামূল্যে","zh":"周一至周五 8AM-5PM | 免费","en":"Mon–Fri | 8AM–5PM | Free"}.get(lang)
        st.markdown(f'<div class="helpline"><span style="font-size:32px;">📞</span><div><div style="font-size:10px;color:rgba(255,255,255,.4);font-weight:700;text-transform:uppercase;letter-spacing:.5px;">{hl_l}</div><div class="hl-num">16123</div><div style="font-size:11px;color:rgba(255,255,255,.28);">{hl_h}</div></div></div>', unsafe_allow_html=True)

    # ══ CHATBOT ════════════════════════════════════════════════
    elif atab == "chat":
        ct_l = {"bn":"💬 Gemini AI কৃষি চ্যাটবট","zh":"💬 Gemini AI 农业聊天机器人","en":"💬 Gemini AI Agricultural Chatbot"}.get(lang)
        st.markdown(f'<div class="stitle">{ct_l}<span class="ssub">Gemini 1.5 Flash · BRRI Knowledge Base · RAG</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="tri"></div>', unsafe_allow_html=True)

        chat_col, side_col = st.columns([3, 1])

        with side_col:
            qq_l = {"bn":"⚡ দ্রুত প্রশ্ন","zh":"⚡ 快速提问","en":"⚡ Quick Questions"}.get(lang)
            st.markdown(f'<div style="font-size:11px;font-weight:700;color:rgba(255,255,255,.38);margin-bottom:9px;">{qq_l}</div>', unsafe_allow_html=True)
            for q in QUICK_QUESTIONS.get(lang, QUICK_QUESTIONS["en"]):
                if st.button(f"↗ {q[:34]}{'…' if len(q)>34 else ''}", key=f"qq_{q[:12]}", use_container_width=True):
                    st.session_state.chat_history.append({"role":"user","text":q,"image":False,"voice":False})
                    with st.spinner("🤖"):
                        res = chat_with_gemini(q, lang, udist, st.session_state.chat_history[:-1])
                    st.session_state.chat_history.append({"role":"bot","text":res["answer"],"source":res.get("source",""),"confidence":res.get("confidence",0),"related":res.get("related",[])})
                    log_chat(sid, uname, udist, lang, "user", q)
                    log_chat(sid, uname, udist, lang, "bot", res["answer"], model=res.get("model",""))
                    st.rerun()
            st.markdown("---")
            if st.button({"bn":"🗑️ মুছুন","zh":"🗑️ 清除","en":"🗑️ Clear"}.get(lang), use_container_width=True, key="clr"):
                st.session_state.chat_history = []; st.rerun()
            # Model info
            api_set = bool(st.secrets.get("GEMINI_API_KEY", "")) if hasattr(st, "secrets") else False
            status = "🟢 Gemini Active" if api_set else "🟡 RAG Only"
            st.markdown(f'<div style="font-size:10px;color:rgba(255,255,255,.3);text-align:center;padding:8px 0;">{status}</div>', unsafe_allow_html=True)

        with chat_col:
            greet = {
                "bn": f"আস্সালামুয়ালাইকুম {uname}! 🌾 আমি Edge-Agri AI, Gemini দ্বারা চালিত। ধান, সবজি, ফলমূল — যেকোনো কৃষি সমস্যা বলুন। টেক্সট, ছবি বা ভয়েসে প্রশ্ন করুন।",
                "zh": f"您好 {uname}！🌾 我是Edge-Agri AI，由Gemini驱动。请告诉我您的农业问题——水稻、蔬菜或水果。可以通过文字、图片或语音提问。",
                "en": f"Hello {uname}! 🌾 I'm Edge-Agri AI, powered by Gemini. Ask me about rice, vegetables, fruits — any farming problem. Use text, image, or voice.",
            }

            st.markdown('<div class="chat-shell">', unsafe_allow_html=True)
            st.markdown(f'''<div class="chat-head">
              <div class="bot-av">🤖</div>
              <div><div class="bot-name">Edge-Agri AI</div>
              <div class="bot-st">● Gemini 1.5 Flash · BRRI KB</div></div>
            </div>''', unsafe_allow_html=True)

            # Messages
            msgs = '<div class="chat-msgs" id="cm">'
            if not st.session_state.chat_history:
                msgs += f'<div class="msg-row"><div class="msg-av av-bot">🤖</div><div class="msg-bub bub-bot">{greet.get(lang,greet["en"])}</div></div>'
            for m in st.session_state.chat_history:
                if m["role"] == "user":
                    ico = "🖼️" if m.get("image") else ("🎤" if m.get("voice") else "👤")
                    msgs += f'<div class="msg-row usr"><div class="msg-av av-usr">{ico}</div><div class="msg-bub bub-usr">{m["text"]}</div></div>'
                else:
                    src = f'<div class="src-tag">📖 {m["source"]}</div>' if m.get("source") else ""
                    msgs += f'<div class="msg-row"><div class="msg-av av-bot">🤖</div><div class="msg-bub bub-bot">{m["text"]}{src}</div></div>'
            msgs += '<div id="ce"></div></div>'
            msgs += '<script>var x=document.getElementById("ce");if(x)x.scrollIntoView({behavior:"smooth"});</script>'
            st.markdown(msgs, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

            # Related questions
            if st.session_state.chat_history and st.session_state.chat_history[-1].get("related"):
                rqs = st.session_state.chat_history[-1]["related"][:3]
                if rqs:
                    rc = st.columns(len(rqs))
                    for ci, rq in enumerate(rqs):
                        with rc[ci]:
                            if st.button(rq[:28]+"…" if len(rq)>28 else rq, key=f"rq_{rq[:8]}"):
                                st.session_state.chat_history.append({"role":"user","text":rq,"image":False,"voice":False})
                                with st.spinner("🤖"):
                                    res = chat_with_gemini(rq, lang, udist, st.session_state.chat_history[:-1])
                                st.session_state.chat_history.append({"role":"bot","text":res["answer"],"source":res.get("source",""),"confidence":res.get("confidence",0),"related":res.get("related",[])})
                                log_chat(sid, uname, udist, lang, "user", rq)
                                log_chat(sid, uname, udist, lang, "bot", res["answer"])
                                st.rerun()

            # Input modes
            im_opts = [
                {"bn":"✍️ টেক্সট","zh":"✍️ 文字","en":"✍️ Text"}.get(lang),
                {"bn":"🖼️ ছবি","zh":"🖼️ 图片","en":"🖼️ Image"}.get(lang),
                {"bn":"🎤 ভয়েস","zh":"🎤 语音","en":"🎤 Voice"}.get(lang),
            ]
            im = st.radio("", im_opts, horizontal=True, key="imr", label_visibility="collapsed")

            if im_opts[0] in im:  # Text
                with st.form("cf", clear_on_submit=True):
                    ci2, cb2 = st.columns([5,1])
                    with ci2:
                        ui = st.text_input("q", placeholder={"bn":"প্রশ্ন লিখুন... (যেমন: ধানে ব্লাস্ট হলে কী করবো?)","zh":"输入问题...","en":"Ask anything... (e.g. rice blast treatment?)"}.get(lang), label_visibility="collapsed")
                    with cb2:
                        sent = st.form_submit_button({"bn":"পাঠান","zh":"发送","en":"Send"}.get(lang), use_container_width=True, type="primary")
                if sent and ui.strip():
                    st.session_state.chat_history.append({"role":"user","text":ui,"image":False,"voice":False})
                    with st.spinner({"bn":"Gemini ভাবছে...","zh":"Gemini思考中...","en":"Gemini thinking..."}.get(lang)):
                        res = chat_with_gemini(ui, lang, udist, st.session_state.chat_history[:-1])
                    st.session_state.chat_history.append({"role":"bot","text":res["answer"],"source":res.get("source",""),"confidence":res.get("confidence",0),"related":res.get("related",[])})
                    log_chat(sid, uname, udist, lang, "user", ui)
                    log_chat(sid, uname, udist, lang, "bot", res["answer"])
                    st.rerun()

            elif im_opts[1] in im:  # Image
                iup = st.file_uploader({"bn":"ফসলের ছবি আপলোড করুন","zh":"上传作物图片","en":"Upload crop image"}.get(lang), type=["jpg","jpeg","png","webp"], key="cimg")
                if iup:
                    pv, qq = st.columns([1,2])
                    with pv:
                        st.image(iup, use_container_width=True)
                    with qq:
                        iq = st.text_input("iq", placeholder={"bn":"ছবি সম্পর্কে প্রশ্ন...","zh":"关于图片的问题...","en":"Question about this image..."}.get(lang), label_visibility="collapsed")
                        if st.button({"bn":"🔍 Gemini AI দিয়ে বিশ্লেষণ করুন","zh":"🔍 Gemini AI分析","en":"🔍 Analyze with Gemini AI"}.get(lang), key="isend", type="primary", use_container_width=True):
                            img = Image.open(iup)
                            q2 = iq if iq.strip() else {"bn":"এই ফসলের সমস্যা কী? পরামর্শ দিন।","zh":"这种作物有什么问题？请给出建议。","en":"What's the problem with this crop? Give advice."}.get(lang)
                            display_q = f"[🖼️ {iup.name}] {q2}"
                            st.session_state.chat_history.append({"role":"user","text":display_q,"image":True,"voice":False})
                            with st.spinner({"bn":"Gemini ছবি বিশ্লেষণ করছে...","zh":"Gemini分析图片...","en":"Gemini analyzing image..."}.get(lang)):
                                res = chat_with_gemini(q2, lang, udist, st.session_state.chat_history[:-1], image=img)
                            st.session_state.chat_history.append({"role":"bot","text":res["answer"],"source":res.get("source",""),"confidence":res.get("confidence",0),"related":res.get("related",[])})
                            log_chat(sid, uname, udist, lang, "user", display_q, image_used=1)
                            log_chat(sid, uname, udist, lang, "bot", res["answer"])
                            st.rerun()

            else:  # Voice
                import streamlit.components.v1 as components
                lc_code = {"bn":"bn-BD","zh":"zh-CN","en":"en-US"}.get(lang,"bn-BD")
                components.html(voice_html(lc_code), height=200)
                st.caption({"bn":"💡 Chrome browser এ সবচেয়ে ভালো কাজ করে। ভয়েস রেকর্ড করে 'Use This Text' ক্লিক করুন, তারপর নিচে সাবমিট করুন।","zh":"💡 Chrome浏览器效果最佳。录制语音后点击'使用此文本'，然后在下方提交。","en":"💡 Works best in Chrome. Record voice, click 'Use This Text', then submit below."}.get(lang))
                params = st.query_params
                voice_txt = params.get("vt","")
                if voice_txt:
                    with st.form("vf", clear_on_submit=True):
                        vi = st.text_input("vt", value=voice_txt, label_visibility="collapsed")
                        vs = st.form_submit_button({"bn":"🎤 এই প্রশ্ন পাঠান","zh":"🎤 发送此问题","en":"🎤 Send Voice Question"}.get(lang), use_container_width=True, type="primary")
                    if vs and vi.strip():
                        st.session_state.chat_history.append({"role":"user","text":vi,"image":False,"voice":True})
                        with st.spinner({"bn":"Gemini ভাবছে...","zh":"Gemini思考中...","en":"Gemini thinking..."}.get(lang)):
                            res = chat_with_gemini(vi, lang, udist, st.session_state.chat_history[:-1])
                        st.session_state.chat_history.append({"role":"bot","text":res["answer"],"source":res.get("source",""),"confidence":res.get("confidence",0),"related":res.get("related",[])})
                        log_chat(sid, uname, udist, lang, "user", vi, voice_used=1)
                        log_chat(sid, uname, udist, lang, "bot", res["answer"])
                        st.query_params.clear()
                        st.rerun()

    # ══ DISEASE DETECTION ══════════════════════════════════════
    elif atab == "detect":
        dt_l = {"bn":"🔬 উদ্ভিদ রোগ শনাক্তকরণ","zh":"🔬 植物病害检测","en":"🔬 Plant Disease Detection"}.get(lang)
        ds_l = {"bn":"YOLOv8 + Gemini Vision · ৩৮ ধরনের রোগ · ১৪ ধরনের উদ্ভিদ","zh":"YOLOv8 + Gemini Vision · 38种病害 · 14种植物","en":"YOLOv8 + Gemini Vision · 38 Disease Classes · 14 Plant Types"}.get(lang)
        st.markdown(f'<div class="stitle">{dt_l}<span class="ssub">{ds_l}</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="tri"></div>', unsafe_allow_html=True)

        d1, d2 = st.columns([1, 1.1])
        with d1:
            up = st.file_uploader(
                {"bn":"📷 উদ্ভিদের পাতার ছবি আপলোড করুন (JPG/PNG)","zh":"📷 上传植物叶片图片 (JPG/PNG)","en":"📷 Upload Plant Leaf Image (JPG/PNG)"}.get(lang),
                type=["jpg","jpeg","png","webp"], key="dimg"
            )
            if not up:
                st.markdown(f'''<div class="upload-zone">
                  <div style="font-size:56px;opacity:.45;margin-bottom:12px;">🌿</div>
                  <div style="font-size:14px;font-weight:700;color:rgba(255,255,255,.5);margin-bottom:5px;">
                    {"ছবি ড্র্যাগ করুন বা ক্লিক করুন" if lang=="bn" else ("拖放图片或点击上传" if lang=="zh" else "Drag & drop or click to upload")}
                  </div>
                  <div style="font-size:11px;color:rgba(255,255,255,.25);">JPG · PNG · WEBP · max 10MB</div>
                  <div style="margin-top:12px;font-size:11px;color:rgba(74,222,128,.5);">
                    🤖 YOLOv8 → Gemini Vision fallback
                  </div>
                </div>''', unsafe_allow_html=True)
            else:
                img = Image.open(up)
                st.image(img, use_container_width=True, caption=up.name)
                db_l = {"bn":"🔬 YOLOv8/Gemini দিয়ে রোগ শনাক্ত করুন","zh":"🔬 YOLOv8/Gemini检测病害","en":"🔬 Detect with YOLOv8/Gemini"}.get(lang)
                if st.button(db_l, type="primary", use_container_width=True, key="dbtn"):
                    with st.spinner({"bn":"AI বিশ্লেষণ করছে...","zh":"AI分析中...","en":"AI analyzing..."}.get(lang)):
                        result = detect_disease(img, lang)
                    st.session_state.last_detection = result
                    log_detection(
                        uname, udist, up.name,
                        result.get("plant_type","Unknown"),
                        result.get("disease","Unknown"),
                        result.get("confidence",0),
                        result.get("severity","Unknown"),
                        1 if result.get("is_healthy") else 0,
                        result.get("model","unknown"),
                        result.get("recommendation","")
                    )
                    st.rerun()

            with st.expander({"bn":"🌱 সমর্থিত উদ্ভিদ","zh":"🌱 支持的植物","en":"🌱 Supported Plants"}.get(lang)):
                plants = ["🍎 Apple","🫐 Blueberry","🍒 Cherry","🌽 Corn/Maize","🍇 Grape","🍊 Orange","🍑 Peach","🌶️ Pepper","🥔 Potato","🍓 Strawberry","🍅 Tomato","🌱 Soybean","🫑 Squash","🌿 Raspberry"]
                pc = st.columns(2)
                for i,p in enumerate(plants):
                    pc[i%2].markdown(f"<small style='color:rgba(255,255,255,.42);'>{p}</small>", unsafe_allow_html=True)

        with d2:
            res = st.session_state.last_detection
            rl_l = {"bn":"📋 শনাক্তকরণ ফলাফল","zh":"📋 检测结果","en":"📋 Detection Result"}.get(lang)
            if res:
                st.markdown(f'<div class="stitle">{rl_l}</div>', unsafe_allow_html=True)
                sv = res.get("severity","None")
                is_ok = res.get("is_healthy", False)
                cc_map = {"None":"rc-healthy","Low":"rc-warn","Medium":"rc-warn","High":"rc-danger","Critical":"rc-critical"}
                rc = cc_map.get(sv,"rc-warn") if not is_ok else "rc-healthy"
                pl_l  = {"bn":"উদ্ভিদ","zh":"植物","en":"Plant"}.get(lang)
                sv_l  = {"bn":"তীব্রতা","zh":"严重程度","en":"Severity"}.get(lang)
                cf_l  = {"bn":"নির্ভুলতা","zh":"置信度","en":"Confidence"}.get(lang)
                ml_l  = {"bn":"মডেল","zh":"模型","en":"Model"}.get(lang)

                if is_ok:
                    hl_l = {"bn":"✅ সুস্থ উদ্ভিদ","zh":"✅ 健康植物","en":"✅ Healthy Plant"}.get(lang)
                    st.markdown(f'''<div class="result-card rc-healthy" style="text-align:center;padding:32px;">
                      <div style="font-size:64px;margin-bottom:10px;">✅</div>
                      <div class="r-head" style="color:#4ade80;">{hl_l}</div>
                      <div class="r-sub">🌿 {res.get("plant_type","")}</div>
                      <div class="badge-row" style="justify-content:center;">
                        <span class="badge b-g">{cf_l}: {res.get("confidence_pct","")}</span>
                        <span class="badge b-b">{ml_l}: {res.get("model","")}</span>
                      </div>
                    </div>''', unsafe_allow_html=True)
                else:
                    bc = {"High":"b-r","Critical":"b-r","Medium":"b-y"}.get(sv,"b-y")
                    st.markdown(f'''<div class="result-card {rc}">
                      <div style="font-size:10px;color:rgba(255,255,255,.3);margin-bottom:5px;font-weight:700;text-transform:uppercase;">{pl_l}: {res.get("plant_type","")}</div>
                      <div class="r-head">⚠️ {res.get("disease_display","")}</div>
                      <div class="r-sub">{res.get("disease","")}</div>
                      <div class="badge-row">
                        <span class="badge {bc}">{sv_l}: {res.get("severity_display","")}</span>
                        <span class="badge b-b">{cf_l}: {res.get("confidence_pct","")}</span>
                        <span class="badge b-p">{ml_l}: {res.get("model","")}</span>
                      </div>
                    </div>''', unsafe_allow_html=True)

                if res.get("symptoms"):
                    sym_l = {"bn":"🔍 লক্ষণ","zh":"🔍 症状","en":"🔍 Symptoms"}.get(lang)
                    st.info(f"**{sym_l}:** {res['symptoms']}")

                rec_l = {"bn":"💊 প্রতিকার ও পরামর্শ","zh":"💊 防治建议","en":"💊 Treatment & Recommendation"}.get(lang)
                st.success(f"**{rec_l}:**\n\n{res.get('recommendation','')}")

                # Also send to chatbot
                if st.button({"bn":"💬 AI দিয়ে বিস্তারিত পরামর্শ নিন","zh":"💬 获取AI详细建议","en":"💬 Get Detailed AI Advice"}.get(lang), key="det2chat"):
                    q = f"আমার {res.get('plant_type','')} গাছে {res.get('disease_display','')} রোগ হয়েছে। বিস্তারিত চিকিৎসা ও প্রতিরোধ ব্যবস্থা বলুন।" if lang=="bn" else \
                        f"My {res.get('plant_type','')} has {res.get('disease_display','')}. Give detailed treatment and prevention." if lang=="en" else \
                        f"我的{res.get('plant_type','')}患有{res.get('disease_display','')}。请给出详细治疗和预防方法。"
                    st.session_state.chat_history.append({"role":"user","text":q,"image":False,"voice":False})
                    with st.spinner("Gemini..."):
                        r2 = chat_with_gemini(q, lang, udist, st.session_state.chat_history[:-1])
                    st.session_state.chat_history.append({"role":"bot","text":r2["answer"],"source":r2.get("source",""),"confidence":r2.get("confidence",0),"related":r2.get("related",[])})
                    st.session_state.user_tab = "chat"
                    st.rerun()
            else:
                st.markdown('''<div style="text-align:center;padding:70px 20px;color:rgba(255,255,255,.1);">
                  <div style="font-size:80px;margin-bottom:12px;">🌿</div>
                  <div style="font-size:14px;font-weight:600;">Upload an image to detect disease</div>
                  <div style="font-size:11px;margin-top:6px;opacity:.7;">YOLOv8 → Gemini Vision fallback</div>
                </div>''', unsafe_allow_html=True)

    # ══ MARKET PRICES ══════════════════════════════════════════
    elif atab == "market":
        mt_l = {"bn":"📊 আজকের কৃষি বাজার মূল্য","zh":"📊 今日农业市场价格","en":"📊 Today's Agricultural Market Prices"}.get(lang)
        ms_l = {"bn":"সূত্র: কৃষি বিপণন অধিদপ্তর · আজ আপডেট","zh":"来源：农业营销局 · 今日更新","en":"Source: Dept. of Agricultural Marketing · Updated today"}.get(lang)
        st.markdown(f'<div class="stitle">{mt_l}<span class="ssub">{ms_l}</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="tri"></div>', unsafe_allow_html=True)

        prices = get_market_prices()
        if prices:
            ch_l = {"bn":"ফসল","zh":"作物","en":"Crop"}.get(lang)
            uh_l = {"bn":"একক","zh":"单位","en":"Unit"}.get(lang)
            ph_l = {"bn":"মূল্য (৳)","zh":"价格 (৳)","en":"Price (৳)"}.get(lang)
            xh_l = {"bn":"পরিবর্তন","zh":"变化","en":"Change"}.get(lang)
            st.markdown(f'<div class="mkt-row" style="background:transparent;border:none;"><div style="font-size:10px;font-weight:800;color:rgba(255,255,255,.25);text-transform:uppercase;letter-spacing:.5px;">{ch_l}</div><div style="font-size:10px;font-weight:800;color:rgba(255,255,255,.25);text-transform:uppercase;letter-spacing:.5px;">{uh_l}</div><div style="font-size:10px;font-weight:800;color:rgba(255,255,255,.25);text-transform:uppercase;letter-spacing:.5px;">{ph_l}</div><div style="font-size:10px;font-weight:800;color:rgba(255,255,255,.25);text-transform:uppercase;letter-spacing:.5px;">{xh_l}</div></div>', unsafe_allow_html=True)
            for p in prices:
                crop = p.get(f"crop_name_{lang}", p.get("crop_name_en",""))
                unit = p.get(f"unit_{lang}", p.get("unit_en",""))
                price_val = f"৳{int(p['price_bdt'])}"
                chg = p.get("price_change", 0)
                if chg > 0: cc,ci = "c-up","↑"
                elif chg < 0: cc,ci = "c-dn","↓"
                else: cc,ci = "c-flat","→"
                st.markdown(f'<div class="mkt-row"><div class="m-crop">{crop}</div><div class="m-unit">{unit}</div><div class="m-price">{price_val}</div><div class="m-chg {cc}">{ci} {abs(chg):.1f}%</div></div>', unsafe_allow_html=True)
        note_l = {"bn":"⚠️ দাম পরিবর্তনশীল। সঠিক দামের জন্য স্থানীয় বাজারে যোগাযোগ করুন।","zh":"⚠️ 价格可能变动。请联系当地市场获取准确价格。","en":"⚠️ Prices may vary. Contact your local market for accuracy."}.get(lang)
        st.markdown(f"<br><div style='font-size:10px;color:rgba(255,255,255,.2);'>{note_l}</div>", unsafe_allow_html=True)

    # ══ CROP CALENDAR ══════════════════════════════════════════
    elif atab == "calendar":
        cal_l = {"bn":"🗓️ বাংলাদেশ ফসল মৌসুম ক্যালেন্ডার","zh":"🗓️ 孟加拉国作物季节日历","en":"🗓️ Bangladesh Crop Season Calendar"}.get(lang)
        cal_s = {"bn":"বোরো · আমন · আউশ","zh":"博罗 · 阿曼 · 阿乌什","en":"Boro · Aman · Aus"}.get(lang)
        st.markdown(f'<div class="stitle">{cal_l}<span class="ssub">{cal_s}</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="tri"></div>', unsafe_allow_html=True)

        cal = CROP_CALENDAR.get(lang, CROP_CALENDAR["en"])
        nm = datetime.datetime.now().strftime("%b")
        months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
        sc = {"boro":"#f59e0b","aman":"#4ade80","aus":"#22d3ee"}
        cal_html = '<div class="cal-grid">'
        for m in months:
            sn2,sk2,si2 = cal.get(m,("","aman","🌾"))
            clr = sc.get(sk2,"#fff")
            is_now = m==nm
            cal_html += f'<div class="cal-m {sk2} {"now" if is_now else ""}"><div class="cal-mn" style="color:{"#fff" if is_now else "rgba(255,255,255,.48)"};">{m}</div><div class="cal-sn" style="color:{clr};">{si2} {sn2}</div>{"<div style=\"font-size:9px;color:#4ade80;margin-top:2px;\">◀ Now</div>" if is_now else ""}</div>'
        cal_html += '</div>'
        st.markdown(cal_html, unsafe_allow_html=True)

        # Legend
        lg_l = {"bn":"মৌসুম সূচক","zh":"季节图例","en":"Season Legend"}.get(lang)
        st.markdown(f"<br><div class='stitle'>{lg_l}</div>", unsafe_allow_html=True)
        LEG = {
            "bn":[("🟡 বোরো","নভেম্বর–এপ্রিল","শীত মৌসুম। উচ্চ ফলনশীল। সেচ নির্ভর।","BRRI dhan28/29/81/92"),
                  ("🟢 আমন","আগস্ট–নভেম্বর","বর্ষা মৌসুম। বৃষ্টিনির্ভর। প্রধান ফসল।","BRRI dhan49/52/87/95"),
                  ("🔵 আউশ","মে–আগস্ট","গ্রীষ্ম মৌসুম। খরা সহনশীল।","BRRI dhan48/65, BR14/16")],
            "en":[("🟡 Boro","November–April","Winter season. High yield. Irrigation-dependent.","BRRI dhan28/29/81/92"),
                  ("🟢 Aman","August–November","Monsoon season. Rain-fed. Main crop.","BRRI dhan49/52/87/95"),
                  ("🔵 Aus","May–August","Summer season. Drought-tolerant.","BRRI dhan48/65, BR14/16")],
            "zh":[("🟡 博罗","11月–4月","冬季。高产。依赖灌溉。","BRRI dhan28/29/81/92"),
                  ("🟢 阿曼","8月–11月","雨季。雨养。主要作物。","BRRI dhan49/52/87/95"),
                  ("🔵 阿乌什","5月–8月","夏季。耐旱品种。","BRRI dhan48/65, BR14/16")],
        }
        vc = st.columns(3)
        for col,(iname,period,desc,var) in zip(vc, LEG.get(lang,LEG["en"])):
            with col:
                st.markdown(f'<div class="tip-card"><div class="tip-title">{iname} · {period}</div><div class="tip-body">{desc}<br><br><span style="color:rgba(74,222,128,.7);">🌾 {var}</span></div></div>', unsafe_allow_html=True)

        # Seasonal tips for current season
        st_l = {"bn":"এই মৌসুমের পরামর্শ","zh":"本季节建议","en":"This Season's Tips"}.get(lang)
        st.markdown(f"<br><div class='stitle'>💡 {st_l}</div>", unsafe_allow_html=True)
        nm2 = datetime.datetime.now().strftime("%b")
        cal2 = CROP_CALENDAR.get(lang,CROP_CALENDAR["en"])
        _,skey2,_ = cal2.get(nm2,("","aman","🌾"))
        for title,body in SEASONAL_TIPS.get(lang,SEASONAL_TIPS["en"]).get(skey2,[]):
            st.markdown(f'<div class="tip-card"><div class="tip-title">{title}</div><div class="tip-body">{body}</div></div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
# ADMIN LOGIN
# ════════════════════════════════════════════════════════════════
elif st.session_state.page == "admin_login":
    st.markdown(topbar_html(), unsafe_allow_html=True)
    if st.button("← " + {"bn":"ফিরে যান","zh":"返回","en":"Back"}.get(lang), key="bal"):
        go("landing")

    st.markdown("<br>", unsafe_allow_html=True)
    _, col, _ = st.columns([1,1.1,1])
    with col:
        st.markdown('''<div class="auth-card ani">
          <div class="auth-head admin">
            <div class="auth-ico admin">🔐</div>
            <div class="auth-title">Admin Portal</div>
            <div class="auth-sub">Restricted Access · Administrators Only</div>
          </div>
        </div>''', unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        with st.form("alf"):
            username = st.text_input("👤 Username", placeholder="admin")
            password = st.text_input("🔑 Password", type="password", placeholder="••••••••")
            if st.form_submit_button("🔐 Sign In", use_container_width=True, type="primary"):
                if verify_admin(username, password):
                    st.session_state.admin_logged_in = True
                    st.session_state.admin_user = username
                    go("admin_home")
                else:
                    st.error("❌ Invalid credentials")
        st.caption("Default: **admin** / **admin123**")

# ════════════════════════════════════════════════════════════════
# ADMIN HOME
# ════════════════════════════════════════════════════════════════
elif st.session_state.page == "admin_home":
    import pandas as pd
    from utils.database import (get_stats, get_chat_logs, get_detections,
                                 get_all_kb, add_kb_entry, update_kb_entry,
                                 delete_kb_entry, get_market_prices,
                                 update_market_price, get_farmer_sessions,
                                 get_activity_log, get_all_admins, add_admin)

    if not st.session_state.admin_logged_in:
        go("admin_login")

    st.markdown(topbar_html(name=st.session_state.get("admin_user","admin"), is_admin=True), unsafe_allow_html=True)

    _, lc2 = st.columns([9,1])
    with lc2:
        if st.button("🚪 Logout", key="alo"):
            st.session_state.admin_logged_in = False; go("landing")

    stats = get_stats()
    admin_tabs = {
        "overview":"📊 Overview","farmers":"👨‍🌾 Farmers","chats":"💬 Chats",
        "detections":"🔬 Detections","kb":"📚 Knowledge Base",
        "market":"📈 Market Prices","settings":"⚙️ Settings"
    }
    atab = st.session_state.admin_tab

    # Admin banner
    st.markdown(f"""
    <div class="toppad">
      <div class="admin-banner">
        <div>
          <div style="font-size:19px;font-weight:800;color:#fff;">📊 Admin Dashboard</div>
          <div style="font-size:11px;color:rgba(255,255,255,.3);margin-top:2px;">Welcome, {st.session_state.get('admin_user','admin')} · Edge-Agri Pro System</div>
        </div>
        <div style="color:rgba(255,255,255,.18);font-size:10px;text-align:right;">
          {datetime.datetime.now().strftime('%d %b %Y · %H:%M')}
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

    # Admin nav
    anb = st.columns(len(admin_tabs))
    for i,(k,v) in enumerate(admin_tabs.items()):
        with anb[i]:
            if st.button(v, key=f"atb_{k}"):
                st.session_state.admin_tab = k; st.rerun()

    st.markdown('<div style="padding:20px clamp(12px,2vw,28px);">', unsafe_allow_html=True)

    # ── OVERVIEW ──
    if atab == "overview":
        ac = st.columns(4)
        for col,(val,lbl,clr) in zip(ac,[
            (stats['total_chats'],"Total Chats","#4ade80"),
            (stats['total_detections'],"Detections","#f59e0b"),
            (stats['total_farmers'],"Total Farmers","#f42a41"),
            (stats['kb_count'],"KB Entries","#60a5fa"),
        ]):
            col.markdown(f'<div class="adm-kpi" style="border-top:3px solid {clr};"><div class="adm-kpi-val" style="color:{clr};">{val}</div><div class="adm-kpi-lbl">{lbl}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Today's Activity**")
            st.markdown(f'<div class="tip-card"><div class="tip-title">💬 Chats Today: {stats["today_chats"]}</div><div class="tip-body">👨‍🌾 New Farmers: {stats["today_farmers"]}</div></div>', unsafe_allow_html=True)
        with c2:
            st.markdown("**System Status**")
            api_ok = bool(st.secrets.get("GEMINI_API_KEY","")) if hasattr(st,"secrets") else False
            st.markdown(f'<div class="tip-card"><div class="tip-title">{"🟢 Gemini API: Active" if api_ok else "🟡 Gemini API: Not configured"}</div><div class="tip-body">📚 KB: {stats["kb_count"]} entries · 🔬 Avg confidence: {stats["avg_confidence"]}%</div></div>', unsafe_allow_html=True)

        st.markdown("**Recent Activity Log**")
        logs = get_activity_log(20)
        if logs:
            df = pd.DataFrame(logs)[["action","actor","details","created_at"]]
            st.dataframe(df, use_container_width=True, hide_index=True)

    # ── FARMERS ──
    elif atab == "farmers":
        sessions = get_farmer_sessions(200)
        st.markdown(f"**{len(sessions)} farmer sessions logged**")
        if sessions:
            df = pd.DataFrame(sessions)[["id","farmer_name","district","lang","login_at","last_active"]]
            df.columns = ["#","Name","District","Lang","Login At","Last Active"]
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No farmer sessions yet.")

    # ── CHATS ──
    elif atab == "chats":
        logs = get_chat_logs(500)
        st.markdown(f"**{len(logs)} chat messages**")
        col1, col2 = st.columns(2)
        with col1:
            search_c = st.text_input("🔍 Search chats", placeholder="Search message...")
        with col2:
            lang_f = st.selectbox("Filter by lang", ["All","bn","en","zh"])
        if logs:
            df = pd.DataFrame(logs)
            if search_c:
                df = df[df["message"].str.contains(search_c, case=False, na=False)]
            if lang_f != "All":
                df = df[df["lang"] == lang_f]
            df = df[["id","farmer_name","district","lang","role","message","image_used","voice_used","model_used","created_at"]]
            df.columns = ["#","Farmer","District","Lang","Role","Message","Img","Voice","Model","Time"]
            st.dataframe(df, use_container_width=True, hide_index=True)

    # ── DETECTIONS ──
    elif atab == "detections":
        dets = get_detections(500)
        st.markdown(f"**{len(dets)} detections logged**")
        if dets:
            df = pd.DataFrame(dets)
            df2 = df[["id","farmer_name","district","image_name","plant_type","detected_class","confidence","severity","is_healthy","model_used","created_at"]]
            df2 = df2.copy()
            df2["confidence"] = df2["confidence"].apply(lambda x: f"{round((x or 0)*100,1)}%")
            df2["is_healthy"] = df2["is_healthy"].apply(lambda x: "✅" if x else "❌")
            df2.columns = ["#","Farmer","District","Image","Plant","Disease","Confidence","Severity","Healthy","Model","Time"]
            st.dataframe(df2, use_container_width=True, hide_index=True)
        else:
            st.info("No detections yet.")

    # ── KNOWLEDGE BASE ──
    elif atab == "kb":
        kb_t1, kb_t2, kb_t3 = st.tabs(["📋 View/Edit", "➕ Add Entry", "📤 Bulk Import"])

        with kb_t1:
            srch = st.text_input("🔍 Search", placeholder="Search knowledge base...")
            cat_f = st.selectbox("Category filter", ["All","ধানের রোগ","সার ব্যবস্থাপনা","পোকামাকড়","সেচ ব্যবস্থাপনা","আবহাওয়া ও মৌসুম","ফসল কাটা","মাটি পরীক্ষা","বীজ ব্যবস্থাপনা","জৈব চাষ","অন্যান্য"])
            kb = get_all_kb()
            if srch:
                kb = [k for k in kb if srch.lower() in str(k.get("question_bn","")).lower()
                      or srch.lower() in str(k.get("keywords","")).lower()
                      or srch.lower() in str(k.get("answer_bn","")).lower()]
            if cat_f != "All":
                kb = [k for k in kb if k.get("category") == cat_f]
            st.caption(f"**{len(kb)}** entries found")
            for item in kb:
                with st.expander(f"[{item['category']}] {str(item['question_bn'])[:55]}…"):
                    ec1, ec2 = st.columns([4,1])
                    with ec1:
                        st.markdown(f"**BN:** {str(item['answer_bn'])[:300]}")
                        if item.get('answer_en'): st.caption(f"EN: {str(item['answer_en'])[:150]}")
                        if item.get('answer_zh'): st.caption(f"ZH: {str(item['answer_zh'])[:150]}")
                        st.caption(f"📚 {item['source']} · KW: {item.get('keywords','')} · Used: {item.get('usage_count',0)}x")
                    with ec2:
                        if st.button("🗑️ Delete", key=f"del_{item['id']}"):
                            delete_kb_entry(item["id"])
                            st.success("Deleted!"); st.rerun()

        with kb_t2:
            cats = ["ধানের রোগ","সার ব্যবস্থাপনা","পোকামাকড়","সেচ ব্যবস্থাপনা","আবহাওয়া ও মৌসুম","ফসল কাটা","মাটি পরীক্ষা","বীজ ব্যবস্থাপনা","জৈব চাষ","বাজার ও বিক্রয়","অন্যান্য"]
            with st.form("addkb"):
                e1, e2 = st.columns(2)
                with e1:
                    cat = st.selectbox("Category *", cats)
                    src = st.text_input("Source", value="BRRI Manual 2024")
                with e2:
                    kw = st.text_input("Keywords", placeholder="blast,disease,rice")
                    q_en = st.text_input("Question (EN)", placeholder="Optional English")
                q_bn = st.text_input("Question (বাংলা) *", placeholder="বাংলায় প্রশ্ন লিখুন...")
                a_bn = st.text_area("Answer (বাংলা) *", height=90, placeholder="বিস্তারিত উত্তর বাংলায়...")
                a_en = st.text_area("Answer (English)", height=70, placeholder="Optional English answer...")
                q_zh = st.text_input("Question (中文)", placeholder="Optional Chinese")
                a_zh = st.text_area("Answer (中文)", height=70, placeholder="可选中文答案...")
                if st.form_submit_button("💾 Save Entry", type="primary", use_container_width=True):
                    if q_bn and a_bn:
                        add_kb_entry(cat, q_bn, a_bn, src, kw, q_en, a_en, q_zh, a_zh)
                        st.success("✅ Entry saved!"); st.rerun()
                    else:
                        st.error("Bengali Q&A required!")

        with kb_t3:
            st.markdown("**Bulk import via JSON**")
            sample = '''[{"category":"ধানের রোগ","question_bn":"...", "answer_bn":"...","keywords":"...","source":"BRRI 2024"}]'''
            st.code(sample, language="json")
            ujson = st.text_area("Paste JSON array here:", height=120)
            if st.button("📥 Import", type="primary"):
                if ujson.strip():
                    import json
                    try:
                        items = json.loads(ujson)
                        for it in items:
                            add_kb_entry(
                                it.get("category","অন্যান্য"),
                                it.get("question_bn",""),it.get("answer_bn",""),
                                it.get("source",""),it.get("keywords",""),
                                it.get("question_en",""),it.get("answer_en",""),
                                it.get("question_zh",""),it.get("answer_zh",""),
                            )
                        st.success(f"✅ Imported {len(items)} entries!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Invalid JSON: {e}")

    # ── MARKET PRICES ──
    elif atab == "market":
        st.markdown("**Manage Market Prices**")
        prices = get_market_prices()
        if prices:
            for p in prices:
                with st.expander(f"{p.get('crop_name_en','')} — ৳{p.get('price_bdt',0)}/unit"):
                    mc1, mc2, mc3 = st.columns(3)
                    with mc1:
                        new_price = st.number_input("Price (৳)", value=float(p.get("price_bdt",0)), key=f"pr_{p['id']}")
                    with mc2:
                        new_chg = st.number_input("Change %", value=float(p.get("price_change",0)), step=0.1, key=f"chg_{p['id']}")
                    with mc3:
                        st.markdown("<br>", unsafe_allow_html=True)
                        if st.button("💾 Update", key=f"upd_{p['id']}"):
                            update_market_price(p["id"], new_price, new_chg)
                            st.success("Updated!"); st.rerun()

    # ── SETTINGS ──
    elif atab == "settings":
        st.markdown("**Admin Management**")
        admins = get_all_admins()
        if admins:
            df = pd.DataFrame(admins)[["id","username","email","created_at","last_login"]]
            st.dataframe(df, use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown("**Add New Admin**")
        with st.form("addadmin"):
            na1, na2 = st.columns(2)
            with na1:
                new_un = st.text_input("Username *")
                new_em = st.text_input("Email")
            with na2:
                new_pw = st.text_input("Password *", type="password")
                new_pw2 = st.text_input("Confirm Password *", type="password")
            if st.form_submit_button("➕ Add Admin", type="primary"):
                if new_un and new_pw and new_pw == new_pw2:
                    add_admin(new_un, new_pw, new_em)
                    st.success(f"✅ Admin '{new_un}' added!"); st.rerun()
                elif new_pw != new_pw2:
                    st.error("Passwords don't match!")
                else:
                    st.error("Username and password required!")

        st.markdown("---")
        st.markdown("**API Configuration Guide**")
        st.info("Add `GEMINI_API_KEY` to your Streamlit Cloud secrets:\n\n```toml\n[secrets]\nGEMINI_API_KEY = 'your-key-here'\n```\n\nGet free API key from: https://makersuite.google.com/app/apikey")

        st.markdown("**YOLOv8 Model Setup**")
        st.info("To use YOLOv8 disease detection:\n1. Train or download `plant_disease.pt` model\n2. Place in `/models/plant_disease.pt`\n3. Restart app\n\nWithout model file, app uses Gemini Vision as fallback.")

    st.markdown('</div>', unsafe_allow_html=True)
