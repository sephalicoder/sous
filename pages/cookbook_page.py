"""
pages/cookbook_page.py

WHAT YOU'RE LEARNING:
- How to display dynamic data from a file in Streamlit
- Filter/search UI patterns
- How JSON data becomes a real UI
- Why cookbooks feel like "ownership" (psychology)
"""

import streamlit as st
from utils.cookbook import load_cookbook, delete_recipe, get_stats


def page_cookbook():
    cookbook = load_cookbook()
    stats = get_stats()

    st.markdown("""
    <div class="screen-header">
        <div class="screen-tag">📖 aapka cookbook</div>
        <div class="screen-title">banai hui<br>recipes</div>
        <div class="screen-sub">Yahan woh sab milega jo aapne apne haathon se banaya</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding: 0 20px;'>", unsafe_allow_html=True)

    # ── STATS ROW
    st.markdown(f"""
    <div class="stats-row" style="padding:0; margin-bottom:20px;">
        <div class="stat-badge">
            <div class="stat-num">{stats['total_cooked']}</div>
            <div class="stat-label">baar pakaya</div>
        </div>
        <div class="stat-badge">
            <div class="stat-num">{stats['unique_recipes']}</div>
            <div class="stat-label">recipes</div>
        </div>
        <div class="stat-badge">
            <div class="stat-num">{stats['avg_rating'] or '-'}</div>
            <div class="stat-label">avg rating</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── EMPTY STATE
    if not cookbook:
        st.markdown("""
        <div style="text-align:center; padding: 60px 20px;">
            <div style="font-size:56px; margin-bottom:16px;">🍳</div>
            <div style="font-family:'Playfair Display',serif; font-size:22px;
                        color:var(--cream); margin-bottom:10px;">
                Abhi kuch nahi bana
            </div>
            <div style="font-size:14px; color:var(--muted); line-height:1.7;">
                Pehli recipe banao — hamesha<br>yaadgaar hoti hai pehli dish!
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("🍳 pehli recipe banao"):
            st.session_state.page = "fridge"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)
        return

    # ── FILTER
    st.markdown('<div class="section-title">filter karo</div>', unsafe_allow_html=True)
    filter_rating = st.selectbox(
        "rating se",
        ["sab dikhao", "🤌 perfect", "😍 ekdum mast", "😊 achha tha", "😐 theek tha"],
        label_visibility="collapsed"
    )

    # Apply filter
    filtered = cookbook
    if filter_rating != "sab dikhao":
        filtered = [r for r in cookbook if r.get("rating") == filter_rating]

    st.markdown(f"""
    <div style="font-size:12px; color:var(--muted); margin-bottom:14px;">
        {len(filtered)} recipe{'s' if len(filtered) != 1 else ''} mil{'i' if len(filtered) == 1 else 'i'}
    </div>
    """, unsafe_allow_html=True)

    # ── RECIPE CARDS
    for recipe in reversed(filtered):  # newest first
        rating_emoji = recipe.get("rating", "")
        cook_count = recipe.get("cook_count", 1)

        st.markdown(f"""
        <div class="card" style="border-left: 3px solid var(--orange);">
            <div style="display:flex; justify-content:space-between; align-items:flex-start;">
                <div style="flex:1;">
                    <div class="card-title">{recipe.get('name','')}</div>
                    <div style="font-size:12px; color:var(--orange); margin-bottom:6px;">
                        {recipe.get('hindi_name','')}
                    </div>
                </div>
                <div style="font-size:20px;">{rating_emoji.split()[0] if rating_emoji else '🍳'}</div>
            </div>
            <div style="display:flex; gap:12px; font-size:11px; color:var(--muted); margin-bottom:8px;">
                <span>⏱️ {recipe.get('total_time','')}</span>
                <span>👨‍👩‍👧 {recipe.get('servings','')}</span>
                <span>🔥 {cook_count}x banaya</span>
            </div>
            <div style="font-size:12px; color:var(--muted);">
                📅 {recipe.get('last_cooked', recipe.get('date_cooked',''))}
            </div>
            {f'<div style="font-size:12px; color:var(--orange2); margin-top:8px; font-style:italic;">📝 {recipe.get("notes")}</div>' if recipe.get("notes") else ""}
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🍳 dobara banao", key=f"cook_again_{recipe.get('id')}"):
                st.session_state.selected_recipe_name = recipe.get("name")
                st.session_state.full_recipe = recipe
                st.session_state.current_step = 0
                st.session_state.page = "cooking"
                st.rerun()
        with col2:
            if st.button("🗑️ hatao", key=f"delete_{recipe.get('id')}"):
                delete_recipe(recipe.get("id"))
                st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
