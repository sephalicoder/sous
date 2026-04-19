import streamlit as st
from dotenv import load_dotenv
import os

# ── Change 1: new imports ─────────────────────────────────────────────────────
from utils.cookbook import save_recipe, load_cookbook, update_xp_and_streak, log_mood
from utils.mood_ml import detect_mood_from_text, parse_ingredients_from_text, get_mood_explanation
from pages.cookbook_page import page_cookbook

load_dotenv()

from utils.groq_helper import (
    get_recipe_suggestions,
    get_full_recipe,
    get_substitution,
    get_help_for_step,
)

st.set_page_config(
    page_title="Sous — Ghar Ka Khana",
    page_icon="🍛",
    layout="centered",
    initial_sidebar_state="collapsed",
)


def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&family=Playfair+Display:ital,wght@0,700;1,400&display=swap');
    :root{
        --bg:#FDF6EE;--bg2:#FAF0E4;--card:#FFF8F0;--card2:#F5EAD8;
        --border:#E8D5BC;--orange:#C4541A;--orange2:#E07A2F;--accent:#D4A853;
        --cream:#2C1A0E;--muted:#8B6B4A;--green:#3D7A4F;--red:#B5341A;--nav:#3A1F0D;
    }
    *,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
    .stApp{background:var(--bg)!important;font-family:'Poppins',sans-serif;max-width:430px;margin:0 auto;min-height:100vh;color:var(--cream)!important}
    #MainMenu,footer,header,.stDeployButton{visibility:hidden}
    .block-container{padding:0!important;max-width:430px!important}
    section[data-testid="stSidebar"]{display:none}
    @keyframes fadeUp{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:translateY(0)}}
    @keyframes crossfade{0%{opacity:0;transform:scale(1.05)}10%{opacity:1;transform:scale(1)}25%{opacity:1}35%{opacity:0;transform:scale(.98)}100%{opacity:0}}
    @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}
    @keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.04)}}
    @keyframes popIn{0%{transform:scale(.7);opacity:0}60%{transform:scale(1.08)}100%{transform:scale(1);opacity:1}}
    @keyframes slideUp{from{transform:translateY(32px);opacity:0}to{transform:translateY(0);opacity:1}}
    .hero-wrap{position:relative;width:100%;height:100vh;overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end}
    .slide{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;animation:crossfade 20s infinite}
    .slide:nth-child(1){animation-delay:0s}.slide:nth-child(2){animation-delay:5s}.slide:nth-child(3){animation-delay:10s}.slide:nth-child(4){animation-delay:15s}
    .hero-overlay{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(44,26,14,.05) 0%,rgba(44,26,14,.6) 55%,rgba(44,26,14,.95) 100%);z-index:1}
    .hero-content{position:relative;z-index:2;padding:0 20px 32px}
    .hero-eyebrow{font-size:11px;color:#F5C87A;font-weight:600;letter-spacing:.1em;text-transform:uppercase;margin-bottom:8px}
    .hero-title{font-family:'Playfair Display',serif;font-size:36px;color:#FFF8F0;line-height:1.2;margin-bottom:10px}
    .hero-title em{color:#F5C87A;font-style:italic}
    .hero-sub{font-size:13px;color:rgba(255,248,240,.7);line-height:1.7;margin-bottom:20px}
    .slide-dots{display:flex;gap:6px;margin-bottom:16px}
    .dot{width:6px;height:6px;border-radius:50%;background:rgba(240,234,214,.25)}
    .dot.a{background:var(--orange);width:20px;border-radius:3px}
    .mood-wrap{background:var(--bg2);border-radius:24px 24px 0 0;padding:20px 16px 12px;margin-top:-24px;position:relative;z-index:3;border-top:1px solid var(--border)}
    .section-label{font-size:10px;font-weight:600;color:var(--muted);letter-spacing:.1em;text-transform:uppercase;margin-bottom:12px}
    .mood-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
    .mood-btn{background:var(--card);border:1.5px solid var(--border);border-radius:16px;padding:14px 8px;text-align:center;cursor:pointer;transition:all .2s}
    .mood-btn:hover{background:var(--orange);border-color:var(--orange);transform:scale(1.04)}
    .mood-icon{font-size:22px;display:block;margin-bottom:4px}
    .mood-label{font-size:10px;color:var(--muted);font-weight:500}
    .stat-strip{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;padding:12px 16px}
    .stat-card{background:var(--card);border:1px solid var(--border);border-radius:14px;padding:12px 8px;text-align:center}
    .stat-num{font-size:20px;font-weight:600;color:var(--orange)}
    .stat-sub{font-size:10px;color:var(--muted);margin-top:2px}
    .feature-row{display:grid;grid-template-columns:1fr 1fr;gap:8px;padding:0 16px 16px}
    .feature-card{border-radius:18px;overflow:hidden;position:relative;height:120px;cursor:pointer;transition:transform .2s}
    .feature-card:hover{transform:scale(1.02)}
    .feature-card img{width:100%;height:100%;object-fit:cover}
    .fc-overlay{position:absolute;inset:0;background:linear-gradient(to top,rgba(44,26,14,.72) 0%,rgba(44,26,14,.08) 60%)}
    .fc-label{position:absolute;bottom:10px;left:12px;font-size:12px;font-weight:500;color:#FFF8F0}
    .fc-icon{position:absolute;top:10px;right:10px;font-size:16px}
    .stButton>button{background:var(--card)!important;color:var(--cream)!important;border:1.5px solid var(--border)!important;border-radius:14px!important;padding:12px 16px!important;font-size:14px!important;font-family:'Poppins',sans-serif!important;font-weight:400!important;width:100%!important;transition:all .2s!important}
    .stButton>button:hover{background:var(--orange)!important;border-color:var(--orange)!important;color:#FFF8F0!important;transform:scale(1.02)!important}
    .primary>button{background:var(--orange)!important;border-color:var(--orange)!important;color:#FFF8F0!important;font-weight:500!important;font-size:15px!important;animation:pulse 2s 1s ease infinite}
    .primary>button:hover{background:#A8440E!important;animation:none!important}
    .primary>button:active{transform:scale(.97)!important;animation:none!important}
    .screen-header{padding:40px 16px 16px;animation:fadeUp .4s ease both}
    .s-tag{font-size:10px;color:var(--orange);font-weight:600;letter-spacing:.1em;text-transform:uppercase;margin-bottom:4px}
    .s-title{font-family:'Playfair Display',serif;font-size:26px;color:var(--cream);line-height:1.3;margin-bottom:4px}
    .s-sub{font-size:13px;color:var(--muted);line-height:1.6}
    .recipe-card{background:var(--card);border:1px solid var(--border);border-radius:20px;overflow:hidden;margin:0 16px 16px;animation:slideUp .4s ease both;opacity:0;transition:transform .2s,box-shadow .2s}
    .recipe-card:hover{transform:translateY(-3px);box-shadow:0 8px 24px rgba(196,84,26,.12)}
    .recipe-img-wrap{position:relative;height:200px;overflow:hidden}
    .recipe-img-wrap img{width:100%;height:100%;object-fit:cover;transition:transform .4s;display:block}
    .recipe-card:hover .recipe-img-wrap img{transform:scale(1.06)}
    .rc-overlay{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(44,26,14,0) 40%,rgba(44,26,14,.82) 100%)}
    .rc-over-tl{position:absolute;top:12px;left:12px;display:flex;gap:6px}
    .pill{background:rgba(253,246,238,.88);border:1px solid rgba(196,84,26,.22);border-radius:20px;padding:4px 10px;font-size:11px;color:var(--orange);font-weight:500}
    .pill.g{border-color:rgba(61,122,79,.25);color:var(--green)}
    .rc-body{padding:14px 16px 16px}
    .rc-name{font-size:16px;font-weight:600;color:var(--cream);margin-bottom:2px}
    .rc-sub{font-size:11px;color:var(--orange);margin-bottom:8px}
    .rc-why{font-size:12px;color:var(--muted);font-style:italic;margin-bottom:12px;line-height:1.5}
    .missing-row{background:rgba(181,52,26,.07);border:1px solid rgba(181,52,26,.2);border-radius:8px;padding:7px 10px;font-size:11px;color:var(--red);margin-bottom:10px}
    .stTextInput>div>div>input,.stTextArea>div>div>textarea{background:var(--card)!important;border:1.5px solid var(--border)!important;border-radius:12px!important;color:var(--cream)!important;font-family:'Poppins',sans-serif!important;font-size:14px!important}
    .stTextInput>div>div>input:focus,.stTextArea>div>div>textarea:focus{border-color:var(--orange)!important;box-shadow:0 0 0 3px rgba(196,84,26,.12)!important}
    label,.stSelectbox label{color:var(--muted)!important;font-size:12px!important}
    .stSlider>div>div>div>div{background:var(--orange)!important}
    .step-card{background:var(--card);border-left:4px solid var(--orange);border-radius:0 16px 16px 0;padding:20px;margin-bottom:16px;animation:fadeUp .4s ease both;opacity:0}
    .step-num{font-size:10px;text-transform:uppercase;color:var(--accent);font-weight:600;margin-bottom:4px;letter-spacing:.06em}
    .step-text{font-size:15px;color:var(--cream);line-height:1.65}
    .warm-box{background:rgba(196,84,26,.07);border:1px solid rgba(196,84,26,.18);border-radius:12px;padding:14px 16px;font-size:13px;color:var(--orange);line-height:1.7;margin-bottom:14px;animation:fadeUp .4s ease both;opacity:0}
    .timer-box{display:flex;align-items:center;gap:10px;background:rgba(196,84,26,.06);border:1px solid rgba(196,84,26,.16);border-radius:10px;padding:10px 14px;margin-bottom:12px;animation:fadeUp .4s .1s ease both;opacity:0}
    .qty-guide{background:var(--card2);border:1px solid var(--border);border-radius:16px;padding:16px;margin-bottom:14px;animation:fadeUp .3s ease}
    .qty-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:12px}
    .qty-ref{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:10px 8px;text-align:center}
    .qty-ref-icon{font-size:20px;margin-bottom:4px}
    .qty-ref-name{font-size:10px;color:var(--muted)}
    .qty-ref-val{font-size:11px;color:var(--orange);font-weight:500}
    .chips-wrap{display:flex;flex-wrap:wrap;gap:8px;padding:8px 16px 12px;min-height:52px}
    .chip{background:var(--card2);border:1.5px solid var(--border);border-radius:20px;padding:6px 12px;font-size:13px;color:var(--cream);display:inline-flex;align-items:center;gap:6px;animation:fadeUp .3s ease both}
    .chip-x{color:var(--muted);cursor:pointer;font-size:15px;line-height:1}
    .chip-x:hover{color:var(--red)}
    .mood-detect-box{background:rgba(212,168,83,.1);border:1px solid rgba(212,168,83,.3);border-radius:12px;padding:12px 16px;font-size:13px;color:var(--accent);line-height:1.6;margin:0 0 12px}
    .prog-wrap{padding:0 16px;margin-bottom:16px}
    .prog-track{height:5px;background:var(--card2);border-radius:3px;overflow:hidden;border:1px solid var(--border)}
    .prog-fill{height:100%;background:var(--orange);border-radius:3px;transition:width .6s cubic-bezier(.34,1.56,.64,1)}
    .prog-label{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);margin-bottom:6px}
    .complete-wrap{text-align:center;padding:40px 16px;animation:popIn .5s ease}
    .xp-badge{display:inline-block;background:rgba(196,84,26,.1);border:1px solid rgba(196,84,26,.22);border-radius:16px;padding:20px 32px;margin:16px 0}
    .cookbook-card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:14px 16px;margin:0 16px 10px;transition:border-color .2s}
    .cookbook-card:hover{border-color:var(--orange)}
    hr{border:none;border-top:1px solid var(--border)!important;margin:14px 0!important}
    ::-webkit-scrollbar{width:0}
    </style>
    """, unsafe_allow_html=True)


def init_session():
    defaults = {
        "page": "home", "mood": None, "ingredients": [],
        "current_step": 0, "cookbook": [], "xp": 240, "streak": 3,
        "skill_level": "beginner", "recipe_suggestions": None, "full_recipe": None,
        "selected_recipe_name": "", "time_available": "30 min", "servings": "2",
        "liked_recipes": [], "starred_recipes": [],
        "show_help": False, "show_substitution": False, "show_qty": False, "qty_label": "",
        "mood_text": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

    # Load persisted cookbook + user data on first run
    if not st.session_state.cookbook:
        try:
            from utils.cookbook import load_cookbook, _read_json, USER_FILE
            st.session_state.cookbook = list(reversed(load_cookbook()))
            user = _read_json(USER_FILE, {})
            if user.get("xp"):
                st.session_state.xp = user["xp"]
            if user.get("streak"):
                st.session_state.streak = user["streak"]
        except Exception:
            pass


def bottom_nav():
    st.markdown("<br>", unsafe_allow_html=True)
    cols = st.columns(5)
    items = [("🏠", "home"), ("🍳", "fridge"), ("📖", "cookbook"), ("👤", "profile"), ("💬", "help")]
    for i, (icon, target) in enumerate(items):
        with cols[i]:
            if st.button(icon, key=f"nav_{target}_{st.session_state.page}"):
                st.session_state.page = target
                st.rerun()


# ─────────────────────────────────────────────
# HOME
# ─────────────────────────────────────────────
def page_home():
    images = [
        "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=800&q=80",
        "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=800&q=80",
        "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=800&q=80",
        "https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=800&q=80",
    ]
    slides = "".join(f'<div class="slide" style="background-image:url({u})"></div>' for u in images)
    st.markdown(f"""
    <div class="hero-wrap">{slides}
        <div class="hero-overlay"></div>
        <div class="hero-content">
            <div class="slide-dots"><div class="dot a"></div><div class="dot"></div><div class="dot"></div><div class="dot"></div></div>
            <div class="hero-eyebrow">ghar ka khana</div>
            <div class="hero-title">cook like <em>maa</em><br>taught you to</div>
            <div class="hero-sub">AI sous chef — patient, warm, always there.</div>
        </div>
    </div>
    <div class="mood-wrap"><div class="section-label">aaj kaisa feel hai?</div></div>
    """, unsafe_allow_html=True)

    moods = [
        ("😌", "sukoon", "relaxed"), ("😴", "thaka", "tired"), ("🎉", "celebr.", "celebrating"),
        ("🫂", "comfort", "comfort"), ("💪", "healthy", "healthy"), ("🌶️", "spicy", "spicy"),
    ]
    cols = st.columns(3)
    for i, (icon, label, key) in enumerate(moods):
        with cols[i % 3]:
            if st.button(f"{icon}\n{label}", key=f"mood_{key}"):
                st.session_state.mood = key
                st.session_state.page = "fridge"
                st.rerun()

    st.markdown(f"""
    <div class="stat-strip">
        <div class="stat-card"><div class="stat-num">🔥{st.session_state.streak}</div><div class="stat-sub">streak</div></div>
        <div class="stat-card"><div class="stat-num">{len(st.session_state.cookbook) or 12}</div><div class="stat-sub">dishes</div></div>
        <div class="stat-card"><div class="stat-num">{st.session_state.xp}</div><div class="stat-sub">XP</div></div>
    </div>
    <div class="feature-row">
        <div class="feature-card">
            <img src="https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&q=80" alt="cook"/>
            <div class="fc-overlay"></div><div class="fc-label">cook now</div><div class="fc-icon">🍳</div>
        </div>
        <div class="feature-card">
            <img src="https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400&q=80" alt="cookbook"/>
            <div class="fc-overlay"></div><div class="fc-label">cookbook</div><div class="fc-icon">📖</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="primary">', unsafe_allow_html=True)
        if st.button("🍳 cook karte hain"):
            st.session_state.page = "fridge"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
    with col2:
        if st.button("💬 help & support"):
            st.session_state.page = "help"
            st.rerun()
    bottom_nav()


# ─────────────────────────────────────────────
# FRIDGE  — Change 2: mood text box added
# ─────────────────────────────────────────────
def page_fridge():
    mood_banners = {
        "relaxed": "😌 Kuch naya try karte hain",
        "tired": "😴 15 min mein ready",
        "celebrating": "🎉 Kuch khaas!",
        "comfort": "🫂 Ghar jaisi feeling",
        "healthy": "💪 Light aur tasty",
        "spicy": "🌶️ Masaledaar hoga!",
    }

    st.markdown(
        '<div class="screen-header"><div class="s-tag">fridge scan</div>'
        '<div class="s-title">kya hai ghar mein?</div></div>',
        unsafe_allow_html=True,
    )

    # ── Change 2: Natural language mood detection ─────────────────────────────
    st.markdown('<div style="padding:0 16px 4px">', unsafe_allow_html=True)
    how_feeling = st.text_input(
        "Aaj kaisa feel ho raha hai?",
        placeholder="e.g. bahut thak gaya hoon aaj...",
        key="mood_text_input",
        label_visibility="visible",
    )
    if how_feeling:
        detected = detect_mood_from_text(how_feeling)
        st.session_state.mood = detected["mood"]
        explanation = get_mood_explanation(detected)
        st.markdown(
            f'<div class="mood-detect-box">{explanation}</div>',
            unsafe_allow_html=True,
        )
        # Also try to extract any ingredients mentioned in the feeling text
        auto_ings = parse_ingredients_from_text(how_feeling)
        for ing in auto_ings:
            if ing not in st.session_state.ingredients:
                st.session_state.ingredients.append(ing)
    st.markdown("</div>", unsafe_allow_html=True)

    # Show mood banner (from either button or text detection)
    if st.session_state.mood:
        st.markdown(
            f'<div class="warm-box" style="margin:0 16px 12px;opacity:1">'
            f'{mood_banners.get(st.session_state.mood, "")}</div>',
            unsafe_allow_html=True,
        )

    # ── Ingredient chips ──────────────────────────────────────────────────────
    chips_html = "".join(f'<span class="chip">{ing}</span>' for ing in st.session_state.ingredients)
    st.markdown(
        f'<div class="chips-wrap">{chips_html or "<span style=\'color:var(--muted);font-size:13px\'>koi ingredient nahi abhi...</span>"}</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div style="padding:0 16px 4px;font-size:10px;color:var(--muted);'
        'letter-spacing:.08em;text-transform:uppercase;font-weight:600">quick add</div>',
        unsafe_allow_html=True,
    )
    quick = [
        ("🥔", "aloo"), ("🧅", "pyaaz"), ("🍅", "tamatar"), ("🥚", "anda"), ("🥛", "dahi"),
        ("🧀", "paneer"), ("🍚", "chawal"), ("🫘", "dal"), ("🌿", "dhaniya"), ("🧄", "lehsun"),
    ]
    cols_q = st.columns(5)
    for i, (icon, name) in enumerate(quick):
        with cols_q[i % 5]:
            if st.button(f"{icon}", key=f"q_{name}", help=name):
                if name not in st.session_state.ingredients:
                    st.session_state.ingredients.append(name)
                    st.rerun()

    st.markdown('<div style="padding:0 16px">', unsafe_allow_html=True)
    ing_input = st.text_input(
        "", "", placeholder="type ingredient + Enter...",
        label_visibility="collapsed", key="ing_text_input",
    )
    if ing_input:
        for p in ing_input.split(","):
            p = p.strip()
            if p and p not in st.session_state.ingredients:
                st.session_state.ingredients.append(p)
        st.rerun()

    if st.session_state.ingredients:
        to_remove = st.multiselect(
            "remove:", st.session_state.ingredients,
            label_visibility="collapsed", key="remove_ings",
        )
        if to_remove:
            st.session_state.ingredients = [x for x in st.session_state.ingredients if x not in to_remove]
            st.rerun()

    time_val = st.slider("⏱ kitna time?", 10, 90, 30, 5, format="%d min")
    serv_val = st.slider("👥 kitne log?", 1, 8, 2, 1)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<br><div class="primary" style="padding:0 16px">', unsafe_allow_html=True)
    if st.button("✨ recipe dhundo"):
        if st.session_state.ingredients:
            st.session_state.time_available = f"{time_val} min"
            st.session_state.servings = str(serv_val)
            st.session_state.recipe_suggestions = None
            st.session_state.page = "recipe_suggestions"
            st.rerun()
        else:
            st.warning("Pehle kuch ingredients daalo!")
    st.markdown("</div>", unsafe_allow_html=True)
    bottom_nav()


# ─────────────────────────────────────────────
# FOOD IMAGE MAP
# ─────────────────────────────────────────────
FOOD_IMAGES = {
    "aloo":    "https://images.unsplash.com/photo-1645177628172-a5a8a4959e1a?w=600&q=80",
    "dal":     "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=600&q=80",
    "omelette":"https://images.unsplash.com/photo-1510693206972-df098062cb71?w=600&q=80",
    "anda":    "https://images.unsplash.com/photo-1510693206972-df098062cb71?w=600&q=80",
    "egg":     "https://images.unsplash.com/photo-1510693206972-df098062cb71?w=600&q=80",
    "paneer":  "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=600&q=80",
    "chawal":  "https://images.unsplash.com/photo-1516684732162-798a0062be99?w=600&q=80",
    "rice":    "https://images.unsplash.com/photo-1516684732162-798a0062be99?w=600&q=80",
    "biryani": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=600&q=80",
    "chicken": "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d8?w=600&q=80",
    "khichdi": "https://images.unsplash.com/photo-1606491956689-2ea866880c84?w=600&q=80",
    "default": "https://images.unsplash.com/photo-1585937421612-70a008356fbe?w=600&q=80",
}


def get_food_image(name: str) -> str:
    n = name.lower()
    for k, v in FOOD_IMAGES.items():
        if k in n:
            return v
    return FOOD_IMAGES["default"]


# ─────────────────────────────────────────────
# RECIPE SUGGESTIONS
# ─────────────────────────────────────────────
def page_recipe_suggestions():
    st.markdown(
        '<div class="screen-header"><div class="s-tag">✨ recipes</div>'
        '<div class="s-title">yeh ban sakta hai</div><div class="s-sub">Choose karo</div></div>',
        unsafe_allow_html=True,
    )

    if not st.session_state.recipe_suggestions:
        with st.spinner("Sous soch raha hai... 🍳"):
            result = get_recipe_suggestions(
                ingredients=st.session_state.ingredients,
                mood=st.session_state.get("mood", "relaxed"),
                time_available=st.session_state.time_available,
                servings=st.session_state.servings,
            )
            st.session_state.recipe_suggestions = result

    result = st.session_state.recipe_suggestions
    if "error" in result:
        st.markdown(
            f'<div class="warm-box" style="margin:0 16px;opacity:1">⚠️ {result["error"]}</div>',
            unsafe_allow_html=True,
        )
        if st.button("← dobara try karo"):
            st.session_state.recipe_suggestions = None
            st.rerun()
        bottom_nav()
        return

    if result.get("maa_message"):
        st.markdown(
            f'<div class="warm-box" style="margin:0 16px 4px;opacity:1">🫶 {result["maa_message"]}</div>',
            unsafe_allow_html=True,
        )

    for i, recipe in enumerate(result.get("suggestions", [])):
        name    = recipe.get("name", "")
        hindi   = recipe.get("hindi_name", "")
        emoji   = recipe.get("emoji", "🍽")
        why     = recipe.get("why_now", "")
        time_r  = recipe.get("time", "")
        diff    = recipe.get("difficulty", "")
        missing = recipe.get("missing_ingredients", [])
        img_url = get_food_image(name)
        missing_html = (
            f"<div class='missing-row'>⚠️ Chahiye: {', '.join(missing)}</div>"
            if missing else ""
        )
        st.markdown(f"""
        <div class="recipe-card" style="animation-delay:{i*0.12}s">
            <div class="recipe-img-wrap">
                <img src="{img_url}" alt="{name}" loading="lazy"/>
                <div class="rc-overlay"></div>
                <div class="rc-over-tl"><span class="pill">⏱ {time_r}</span><span class="pill g">{diff}</span></div>
            </div>
            <div class="rc-body">
                <div class="rc-name">{emoji} {name}</div>
                <div class="rc-sub">{hindi}</div>
                <div class="rc-why">💬 {why}</div>
                {missing_html}
            </div>
        </div>""", unsafe_allow_html=True)

        c1, c2, c3 = st.columns([1, 1, 3])
        with c1:
            is_starred = name in st.session_state.starred_recipes
            if st.button("⭐" if is_starred else "☆", key=f"star_{i}"):
                if is_starred:
                    st.session_state.starred_recipes.remove(name)
                else:
                    st.session_state.starred_recipes.append(name)
                    st.toast("⭐ Saved!")
                st.rerun()
        with c2:
            is_liked = name in st.session_state.liked_recipes
            if st.button("❤️" if is_liked else "♡", key=f"like_{i}"):
                if is_liked:
                    st.session_state.liked_recipes.remove(name)
                else:
                    st.session_state.liked_recipes.append(name)
                    st.toast("❤️ Liked!")
                st.rerun()
        with c3:
            if st.button("🍳 banate hain →", key=f"pick_{i}"):
                st.session_state.selected_recipe_name = name
                st.session_state.full_recipe = None
                st.session_state.current_step = 0
                st.session_state.show_help = st.session_state.show_substitution = False
                st.session_state.page = "cooking"
                st.rerun()
        st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔄 naye recipes"):
            st.session_state.recipe_suggestions = None
            st.rerun()
    with c2:
        if st.button("← ingredients"):
            st.session_state.page = "fridge"
            st.session_state.recipe_suggestions = None
            st.rerun()
    bottom_nav()


# ─────────────────────────────────────────────
# QUANTITY VISUAL GUIDE
# ─────────────────────────────────────────────
def render_qty_guide(label: str):
    ll = label.lower()
    st.markdown(
        f'<div class="qty-guide">'
        f'<div style="font-size:10px;color:var(--orange);font-weight:600;letter-spacing:.08em;text-transform:uppercase;margin-bottom:4px">📏 quantity guide</div>'
        f'<div style="font-size:18px;font-weight:600;color:var(--cream);margin-bottom:10px">{label}</div>',
        unsafe_allow_html=True,
    )
    if "tbsp" in ll or "tablespoon" in ll:
        st.markdown('<div style="font-size:32px;letter-spacing:4px;margin-bottom:8px">🥄🥄</div><div style="font-size:13px;color:var(--muted);line-height:1.7">1 tbsp = 15 ml<br>3 chhoti chamach = 1 tbsp</div>', unsafe_allow_html=True)
    elif "tsp" in ll or "teaspoon" in ll:
        st.markdown('<div style="font-size:32px;margin-bottom:8px">🥄</div><div style="font-size:13px;color:var(--muted)">1 tsp = 5 ml = 1 chhoti chai chamach</div>', unsafe_allow_html=True)
    elif "pinch" in ll:
        st.markdown('<div style="font-size:36px;margin-bottom:8px">🤏</div><div style="font-size:13px;color:var(--muted)">Anguthe aur do ungliyon ke beech jo aa jaaye</div>', unsafe_allow_html=True)
    elif "medium" in ll and ("pyaaz" in ll or "onion" in ll):
        st.markdown('<div style="font-size:36px;margin-bottom:8px">🧅</div><div style="font-size:13px;color:var(--muted)">Tennis ball jaisa — 100–120g</div>', unsafe_allow_html=True)
    elif "medium" in ll and ("aloo" in ll or "potato" in ll):
        st.markdown('<div style="font-size:36px;margin-bottom:8px">🥔</div><div style="font-size:13px;color:var(--muted)">Cricket ball se thoda chota — 150–180g</div>', unsafe_allow_html=True)
    elif "handful" in ll:
        st.markdown('<div style="font-size:36px;margin-bottom:8px">🤲</div><div style="font-size:13px;color:var(--muted)">Ek haath ki hatheli mein jo aaye</div>', unsafe_allow_html=True)
    elif "cup" in ll:
        st.markdown('<div style="font-size:36px;margin-bottom:8px">☕</div><div style="font-size:13px;color:var(--muted)">1 cup = 240 ml = ek standard chai cup</div>', unsafe_allow_html=True)
    st.markdown("""<div class="qty-grid">
        <div class="qty-ref"><div class="qty-ref-icon">🥄</div><div class="qty-ref-name">1 tsp</div><div class="qty-ref-val">5 ml</div></div>
        <div class="qty-ref"><div class="qty-ref-icon">🥄</div><div class="qty-ref-name">1 tbsp</div><div class="qty-ref-val">15 ml</div></div>
        <div class="qty-ref"><div class="qty-ref-icon">🤏</div><div class="qty-ref-name">pinch</div><div class="qty-ref-val">tiny</div></div>
        <div class="qty-ref"><div class="qty-ref-icon">🧅</div><div class="qty-ref-name">med pyaaz</div><div class="qty-ref-val">100g</div></div>
        <div class="qty-ref"><div class="qty-ref-icon">🥔</div><div class="qty-ref-name">med aloo</div><div class="qty-ref-val">165g</div></div>
        <div class="qty-ref"><div class="qty-ref-icon">🤲</div><div class="qty-ref-name">handful</div><div class="qty-ref-val">1 palm</div></div>
    </div></div>""", unsafe_allow_html=True)
    if st.button("✅ samajh gaya", key="close_qty_btn"):
        st.session_state.show_qty = False
        st.rerun()


# ─────────────────────────────────────────────
# COOKING MODE  — Change 4: save_recipe() wired in
# ─────────────────────────────────────────────
def page_cooking_mode():
    recipe_name = st.session_state.get("selected_recipe_name", "Recipe")

    if not st.session_state.get("full_recipe"):
        with st.spinner("Recipe aa rahi hai... 🍛"):
            st.session_state.full_recipe = get_full_recipe(
                recipe_name=recipe_name,
                ingredients=st.session_state.ingredients,
                servings=st.session_state.servings,
                skill_level=st.session_state.skill_level,
            )

    recipe = st.session_state.full_recipe
    if not recipe or "error" in recipe:
        err = (recipe or {}).get("error", "Load nahi hui")
        st.markdown(f'<div class="warm-box" style="margin:20px;opacity:1">⚠️ {err}</div>', unsafe_allow_html=True)
        if st.button("← wapas"):
            st.session_state.page = "recipe_suggestions"
            st.rerun()
        return

    steps = recipe.get("steps", [])
    total_steps = len(steps)
    current = st.session_state.current_step

    st.markdown(
        f'<div class="screen-header" style="padding-bottom:8px">'
        f'<div class="s-tag">🍳 cooking mode</div>'
        f'<div class="s-title" style="font-size:22px">{recipe.get("recipe_name", recipe_name)}</div>'
        f'<div class="s-sub">{recipe.get("hindi_name", "")} • {recipe.get("total_time", "")} • {recipe.get("servings", "")} log</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    pct = round((current / total_steps) * 100) if total_steps else 0
    st.markdown(
        f'<div class="prog-wrap"><div class="prog-label"><span>Step {min(current+1,total_steps)} / {total_steps}</span><span>{pct}%</span></div>'
        f'<div class="prog-track"><div class="prog-fill" style="width:{pct}%"></div></div></div>',
        unsafe_allow_html=True,
    )

    # ── Ingredient list (step 0) ──────────────────────────────────────────────
    if current == 0:
        st.markdown('<div style="padding:0 16px"><div class="section-label">sab ready karo pehle</div>', unsafe_allow_html=True)
        for ing in recipe.get("ingredients_list", []):
            note   = f" — {ing.get('note', '')}" if ing.get("note") else ""
            amount = ing.get("amount", "")
            item   = ing.get("item", "")
            st.markdown(
                f'<div style="display:flex;justify-content:space-between;align-items:center;'
                f'padding:10px 0;border-bottom:1px solid var(--border);font-size:14px;color:var(--cream)">'
                f'<span>• {item}{note}</span>'
                f'<span style="color:var(--orange);font-weight:500">{amount}</span></div>',
                unsafe_allow_html=True,
            )
            if st.button(f"📏 {amount}?", key=f"qty_{item}"):
                st.session_state.show_qty = True
                st.session_state.qty_label = f"{amount} {item}"
                st.rerun()
        if st.session_state.show_qty:
            render_qty_guide(st.session_state.qty_label)
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown('<div class="primary" style="padding:0 16px">', unsafe_allow_html=True)
        if st.button("✅ ready — shuru karte hain!"):
            st.session_state.current_step = 1
            st.session_state.show_qty = False
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Active step ───────────────────────────────────────────────────────────
    elif current <= total_steps:
        step = steps[current - 1]
        st.markdown('<div style="padding:0 16px">', unsafe_allow_html=True)
        st.markdown(
            f'<div class="step-card">'
            f'<div class="step-num">step {step.get("step_number", current)} / {total_steps}</div>'
            f'<div style="font-size:14px;font-weight:500;color:var(--cream);margin-bottom:10px">{step.get("title", "")}</div>'
            f'<div class="step-text">{step.get("instruction", "")}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        key_ings = step.get("key_ingredients_used") or []
        if key_ings:
            cols_k = st.columns(min(len(key_ings), 3))
            for j, ing in enumerate(key_ings[:3]):
                with cols_k[j]:
                    if st.button(f"📏 {ing}", key=f"qty_{current}_{j}"):
                        st.session_state.show_qty = True
                        st.session_state.qty_label = ing
                        st.rerun()
        if st.session_state.show_qty:
            render_qty_guide(st.session_state.qty_label)

        if step.get("duration"):
            st.markdown(
                f'<div class="timer-box">'
                f'<div><div style="font-size:11px;color:var(--muted)">time</div>'
                f'<div style="font-size:20px;font-weight:600;color:var(--orange2)">{step.get("duration")}</div></div>'
                f'<div style="font-size:12px;color:var(--muted);margin-left:auto">⏱ set timer</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        with st.expander("🤔 kyun?"):
            st.markdown(f'<div style="font-size:13px;color:var(--cream);line-height:1.7">{step.get("why", "")}</div>', unsafe_allow_html=True)
            if step.get("maa_tip"):
                st.markdown(f'<div style="font-size:12px;color:var(--orange2);margin-top:8px;font-style:italic">💛 {step.get("maa_tip")}</div>', unsafe_allow_html=True)

        if step.get("warning"):
            st.markdown(
                f'<div style="background:rgba(181,52,26,.08);border:1px solid rgba(181,52,26,.2);'
                f'border-radius:10px;padding:10px 14px;font-size:13px;color:var(--red);margin-bottom:10px">'
                f'⚠️ {step.get("warning")}</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🎬 kaise karte hain?", key=f"help_{current}"):
                st.session_state.show_help = not st.session_state.show_help
                st.rerun()
        with c2:
            if st.button("🛒 ingredient nahi", key=f"sub_{current}"):
                st.session_state.show_substitution = not st.session_state.show_substitution
                st.rerun()

        if st.session_state.show_help:
            with st.spinner("Quick guide..."):
                hd = get_help_for_step(step.get("instruction", ""), recipe_name)
            if "error" not in hd:
                st.markdown(
                    f'<div class="warm-box" style="opacity:1">'
                    f'<div style="font-weight:500;color:var(--cream);margin-bottom:6px">📖 Simple version:</div>'
                    f'{hd.get("simpler_explanation", "")}'
                    f'<div style="margin-top:10px;color:var(--orange2);font-weight:500">👁 Dekho:</div>'
                    f'{hd.get("visual_cue", "")}'
                    f'<div style="margin-top:10px;color:var(--red);font-weight:500">⚠️ Avoid:</div>'
                    f'{hd.get("common_mistake", "")}'
                    f'<div style="margin-top:10px;font-style:italic">💛 {hd.get("maa_reassurance", "")}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            if st.button("✅ theek hai", key=f"close_help_{current}"):
                st.session_state.show_help = False
                st.rerun()

        if st.session_state.show_substitution:
            st.markdown('<div style="background:var(--card2);border:1px solid var(--border);border-radius:14px;padding:16px;margin-bottom:12px">', unsafe_allow_html=True)
            missing_ing = st.text_input("Kaunsa ingredient nahi?", placeholder="e.g. ghee...", key=f"miss_{current}")
            ca, cs = st.columns(2)
            with ca:
                if st.button("🔁 alternative", key=f"alt_{current}"):
                    if missing_ing:
                        with st.spinner("Jugaad..."):
                            sd = get_substitution(missing_ing, recipe_name, st.session_state.ingredients)
                        for sub in sd.get("substitutions", []):
                            st.markdown(
                                f'<div class="warm-box" style="opacity:1">'
                                f'<strong>{sub.get("substitute")}</strong><br>'
                                f'{sub.get("amount_adjustment", "same")} • {sub.get("effect", "")}<br>'
                                f'💛 {sub.get("maa_says", "")}</div>',
                                unsafe_allow_html=True,
                            )
            with cs:
                st.link_button("⚡ Blinkit", "https://blinkit.com")
                st.link_button("🟣 Zepto", "https://www.zepto.com")
                st.link_button("🧡 Instamart", "https://www.swiggy.com/instamart")
            st.markdown("</div>", unsafe_allow_html=True)
            if st.button("✅ continue", key=f"close_sub_{current}"):
                st.session_state.show_substitution = False
                st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown('<div class="primary">', unsafe_allow_html=True)
        is_last = current >= total_steps
        if st.button(
            "🎉 dish ready hai!" if is_last else "✅ ho gaya — aage →",
            key=f"next_{current}",
        ):
            st.session_state.current_step = total_steps + 1 if is_last else current + 1
            st.session_state.show_help = st.session_state.show_substitution = st.session_state.show_qty = False
            st.rerun()
        st.markdown("</div></div>", unsafe_allow_html=True)

    # ── Completion screen ─────────────────────────────────────────────────────
    else:
        st.markdown(
            f'<div class="complete-wrap">'
            f'<div style="font-size:64px;margin-bottom:8px">🎉</div>'
            f'<div style="font-family:\'Playfair Display\',serif;font-size:28px;color:var(--cream);margin-bottom:8px">Wah! Kya baat hai!</div>'
            f'<div style="font-size:14px;color:var(--muted);line-height:1.7;margin-bottom:12px">{recipe.get("maa_message", "Aapne bahut achha banaya!")}</div>'
            f'<div style="font-size:13px;color:var(--orange2);margin-bottom:20px">{recipe.get("finishing_touch", "")}</div>'
            f'<div class="xp-badge">'
            f'<div style="font-size:34px;font-weight:600;color:var(--orange)">+50 XP</div>'
            f'<div style="font-size:12px;color:var(--muted);margin-top:4px">🔥 {st.session_state.streak + 1} din streak</div>'
            f'</div></div>',
            unsafe_allow_html=True,
        )
        st.markdown('<div style="padding:0 16px">', unsafe_allow_html=True)
        rating = st.select_slider("rating", ["😐", "😊", "😍", "🤌"], label_visibility="collapsed")
        notes  = st.text_input("notes", placeholder="next time thoda aur namak...", label_visibility="collapsed")

        c1, c2, c3 = st.columns(3)
        with c1:
            # ── Change 4: use save_recipe + update_xp_and_streak + log_mood ──
            if st.button("💾 save"):
                save_recipe(recipe, rating=rating, notes=notes)
                update_xp_and_streak(xp_to_add=50)
                log_mood(st.session_state.get("mood", "relaxed"))
                st.success("Cookbook mein save ho gaya! 📖")
        with c2:
            if st.button("🔄 ek aur"):
                st.session_state.page = "recipe_suggestions"
                st.session_state.current_step = 0
                st.session_state.full_recipe = None
                st.rerun()
        with c3:
            if st.button("🏠 home"):
                st.session_state.page = "home"
                st.session_state.current_step = 0
                st.session_state.full_recipe = None
                st.session_state.recipe_suggestions = None
                st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    bottom_nav()


# ─────────────────────────────────────────────
# PROFILE
# ─────────────────────────────────────────────
def page_profile():
    level = (
        "Beginner Chef 🥄" if st.session_state.xp < 500
        else "Home Cook 🍳" if st.session_state.xp < 1000
        else "Kitchen Pro 👨‍🍳"
    )
    st.markdown(
        f'<div class="screen-header"><div class="s-tag">👤 profile</div><div class="s-title">{level}</div></div>'
        f'<div class="stat-strip">'
        f'<div class="stat-card"><div class="stat-num">🔥{st.session_state.streak}</div><div class="stat-sub">streak</div></div>'
        f'<div class="stat-card"><div class="stat-num">{len(st.session_state.cookbook)}</div><div class="stat-sub">dishes</div></div>'
        f'<div class="stat-card"><div class="stat-num">{st.session_state.xp}</div><div class="stat-sub">XP</div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div style="padding:0 16px">', unsafe_allow_html=True)
    st.session_state.skill_level = st.selectbox(
        "🎯 cooking level",
        ["beginner", "intermediate", "advanced"],
        index=["beginner", "intermediate", "advanced"].index(st.session_state.skill_level),
    )
    if st.button("🔄 reset"):
        st.session_state.xp = st.session_state.streak = 0
        st.session_state.cookbook = st.session_state.liked_recipes = st.session_state.starred_recipes = []
        st.session_state.recipe_suggestions = st.session_state.full_recipe = None
        st.toast("Reset ho gaya!")
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    bottom_nav()


# ─────────────────────────────────────────────
# HELP & SUPPORT
# ─────────────────────────────────────────────
def page_help():
    st.markdown("""
    <div style="background:var(--card2);border-radius:0 0 28px 28px;padding:48px 20px 28px;margin-bottom:12px;text-align:center;border-bottom:1px solid var(--border)">
        <div style="font-size:48px;display:block;margin-bottom:8px;animation:float 3s ease infinite">🍛</div>
        <div style="font-family:'Playfair Display',serif;font-size:24px;color:var(--cream);margin-bottom:4px">help & support</div>
        <div style="font-size:13px;color:var(--muted)">Koi bhi sawaal — hum hain yahan</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div style="padding:0 16px"><div class="section-label">contact us</div></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.link_button("✉️  Email us", "mailto:hello@sous.app", use_container_width=True)
        st.link_button("📝  Feedback", "https://forms.gle/example", use_container_width=True)
    with c2:
        st.link_button("💬  WhatsApp", "https://wa.me/919999999999", use_container_width=True)
        st.link_button("🐛  Report bug", "https://github.com", use_container_width=True)

    st.markdown('<div style="padding:8px 16px 0"><div class="section-label">find us</div></div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:0 16px 12px">
        <a href="https://instagram.com" target="_blank" style="text-decoration:none">
            <div style="background:#FDF0F8;border:1.5px solid #D4537E;border-radius:16px;padding:14px;display:flex;align-items:center;gap:10px">
                <span style="font-size:22px">📸</span><div><div style="font-size:13px;font-weight:500;color:#72243E">Instagram</div><div style="font-size:10px;color:#993556">@souschef.app</div></div>
            </div></a>
        <a href="https://youtube.com" target="_blank" style="text-decoration:none">
            <div style="background:#FDF2F0;border:1.5px solid #B5341A;border-radius:16px;padding:14px;display:flex;align-items:center;gap:10px">
                <span style="font-size:22px">▶️</span><div><div style="font-size:13px;font-weight:500;color:#791F1F">YouTube</div><div style="font-size:10px;color:#A32D2D">Recipe videos</div></div>
            </div></a>
        <a href="https://wa.me" target="_blank" style="text-decoration:none">
            <div style="background:#F0FDF4;border:1.5px solid #3D7A4F;border-radius:16px;padding:14px;display:flex;align-items:center;gap:10px">
                <span style="font-size:22px">💬</span><div><div style="font-size:13px;font-weight:500;color:#27500A">WhatsApp</div><div style="font-size:10px;color:#3B6D11">Community</div></div>
            </div></a>
        <a href="https://twitter.com" target="_blank" style="text-decoration:none">
            <div style="background:#F0F6FD;border:1.5px solid #185FA5;border-radius:16px;padding:14px;display:flex;align-items:center;gap:10px">
                <span style="font-size:22px">🐦</span><div><div style="font-size:13px;font-weight:500;color:#0C447C">Twitter / X</div><div style="font-size:10px;color:#185FA5">@sous_app</div></div>
            </div></a>
    </div>""", unsafe_allow_html=True)

    st.markdown('<div style="padding:0 16px"><div class="section-label">faqs</div></div>', unsafe_allow_html=True)
    faqs = [
        ("App free hai?",           "Haan! Basic features bilkul free hain."),
        ("Groq API key?",           "console.groq.com → free account → API Keys → .env mein daalo."),
        ("Recipe kaise save karein?","Recipe card pe ⭐ dabao — Cookbook mein chala jaayega."),
        ("Ingredient nahi hai?",    "Cooking mode mein '🛒 ingredient nahi' dabao — alternative ya delivery option milega."),
        ("Offline kaam karta hai?", "Nahin — Groq API ke liye internet chahiye."),
    ]
    for q, a in faqs:
        with st.expander(q):
            st.markdown(f'<div style="font-size:13px;color:var(--muted);line-height:1.7">{a}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div style="text-align:center;padding:20px 16px;color:var(--muted);font-size:11px">'
        'Sous v1.0 • Made with ❤️ in India<br>Powered by Groq + LLaMA 3.1</div>',
        unsafe_allow_html=True,
    )
    bottom_nav()


# ─────────────────────────────────────────────
# ROUTER  — Change 3: cookbook uses page_cookbook from pages/
# ─────────────────────────────────────────────
def main():
    init_session()
    inject_css()
    page = st.session_state.page
    if   page == "home":               page_home()
    elif page == "fridge":             page_fridge()
    elif page == "recipe_suggestions": page_recipe_suggestions()
    elif page in ("cooking", "recipe_complete"): page_cooking_mode()
    elif page == "cookbook":           page_cookbook()        # ← Change 3
    elif page == "profile":            page_profile()
    elif page == "help":               page_help()
    else:                              page_home()


if __name__ == "__main__":
    main()
