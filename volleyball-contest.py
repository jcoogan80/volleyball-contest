import streamlit as st
import random

st.set_page_config(page_title="🏐 Volleyball Championship", page_icon="🏐", layout="centered")

# ── Session state defaults ──────────────────────────────────────────────────
if "phase" not in st.session_state:
    st.session_state.phase = "setup"
if "players" not in st.session_state:
    st.session_state.players = [f"Player {i+1}" for i in range(9)]
if "games" not in st.session_state:
    st.session_state.games = [
        {"name": "Serving Challenge", "max": 25},
        {"name": "Dig It Out",        "max": 25},
        {"name": "Set & Send",        "max": 17},
        {"name": "Attack Line",       "max": 15},
        {"name": "Scrimmage Royale",  "max": 30},
    ]
if "scores" not in st.session_state:
    st.session_state.scores = {}
if "teams" not in st.session_state:
    st.session_state.teams = None
if "active_game" not in st.session_state:
    st.session_state.active_game = 0

# ── Helpers ─────────────────────────────────────────────────────────────────
def total(player):
    return sum(st.session_state.scores.get(player, {}).get(g["name"], 0)
               for g in st.session_state.games)

def init_scores():
    for p in st.session_state.players:
        if p not in st.session_state.scores:
            st.session_state.scores[p] = {}
        for g in st.session_state.games:
            if g["name"] not in st.session_state.scores[p]:
                st.session_state.scores[p][g["name"]] = 0

def ranked():
    return sorted(st.session_state.players, key=total, reverse=True)

MEDALS = ["🥇", "🥈", "🥉"]
TEAM_COLORS = ["🔴 Team Red", "🔵 Team Blue", "🟢 Team Green"]

# ═══════════════════════════════════════════════════════════════════════════
# SETUP PHASE
# ═══════════════════════════════════════════════════════════════════════════
if st.session_state.phase == "setup":
    st.title("🏐 Championship Day Setup")

    # ── Players ──
    st.subheader("👧 Players")
    updated_players = []
    for i, p in enumerate(st.session_state.players):
        col1, col2 = st.columns([5, 1])
        with col1:
            val = st.text_input(f"Player {i+1}", value=p, key=f"p_{i}", label_visibility="collapsed")
            updated_players.append(val)
        with col2:
            if st.button("✕", key=f"del_p_{i}"):
                st.session_state.players.pop(i)
                st.rerun()
    st.session_state.players = updated_players

    col1, col2 = st.columns([5, 1])
    with col1:
        new_p = st.text_input("New player", placeholder="Add player name...", label_visibility="collapsed", key="new_player")
    with col2:
        if st.button("+ Add", key="add_player"):
            if new_p.strip():
                st.session_state.players.append(new_p.strip())
                st.rerun()

    st.divider()

    # ── Games ──
    st.subheader("🎮 Games & Max Points")
    games_to_keep = []
    for i, g in enumerate(st.session_state.games):
        col1, col2, col3 = st.columns([4, 1, 1])
        with col1:
            g["name"] = st.text_input(f"Game {i+1}", value=g["name"], key=f"g_{i}", label_visibility="collapsed")
        with col2:
            g["max"] = st.number_input("Max", value=g["max"], min_value=1, key=f"gm_{i}", label_visibility="collapsed")
        with col3:
            remove = st.button("✕", key=f"del_g_{i}")
        if not remove:
            games_to_keep.append(g)
    st.session_state.games = games_to_keep

    col1, col2, col3 = st.columns([4, 1, 1])
    with col1:
        new_gname = st.text_input("New game", placeholder="New game name...", label_visibility="collapsed", key="new_gname")
    with col2:
        new_gmax = st.number_input("Max pts", value=20, min_value=1, label_visibility="collapsed", key="new_gmax")
    with col3:
        if st.button("+ Add", key="add_game"):
            if new_gname.strip():
                st.session_state.games.append({"name": new_gname.strip(), "max": new_gmax})
                st.rerun()

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🏆 Start Championship!", use_container_width=True, type="primary"):
            init_scores()
            st.session_state.phase = "scoring"
            st.rerun()
    with col2:
        if st.button("🎲 Random Team Generator", use_container_width=True):
            st.session_state.phase = "teams"
            st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
# TEAM GENERATOR PHASE
# ═══════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "teams":
    st.title("🎲 Random Team Generator")
    n = len(st.session_state.players)
    st.caption(f"{n} players → 3 teams")

    if st.button("🔀 Shuffle Teams!", use_container_width=True, type="primary"):
        shuffled = st.session_state.players.copy()
        random.shuffle(shuffled)
        teams = [[], [], []]
        for i, p in enumerate(shuffled):
            teams[i % 3].append(p)
        st.session_state.teams = teams

    if st.session_state.teams:
        colors = ["#ffcccc", "#cce0ff", "#ccffcc"]
        for i, team in enumerate(st.session_state.teams):
            st.markdown(f"### {TEAM_COLORS[i]}")
            with st.container():
                cols = st.columns(len(team))
                for j, player in enumerate(team):
                    with cols[j]:
                        st.markdown(
                            f"<div style='background:{colors[i]};padding:10px;border-radius:10px;"
                            f"text-align:center;font-weight:bold;font-size:16px'>{player}</div>",
                            unsafe_allow_html=True
                        )
            st.write("")

    if st.button("← Back to Setup", use_container_width=True):
        st.session_state.phase = "setup"
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
# SCORING PHASE
# ═══════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "scoring":
    init_scores()
    st.title("🏐 Live Scoring")

    # Game selector
    game_names = [g["name"] for g in st.session_state.games]
    active = st.session_state.active_game
    selected = st.radio("Select Game", game_names, index=active, horizontal=True, label_visibility="collapsed")
    st.session_state.active_game = game_names.index(selected)
    game = st.session_state.games[st.session_state.active_game]

    st.subheader(f"📋 {game['name']}  —  Max: {game['max']} pts")
    st.divider()

    for player in st.session_state.players:
        cur = st.session_state.scores[player][game["name"]]
        pct = int((cur / game["max"]) * 100) if game["max"] > 0 else 0

        col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])
        with col1:
            st.markdown(f"**{player}**")
            st.progress(min(pct, 100))
        with col2:
            st.metric("pts", cur, label_visibility="collapsed")
            st.caption(f"{cur} pts")
        with col3:
            if st.button("−1", key=f"sub1_{player}_{game['name']}"):
                st.session_state.scores[player][game["name"]] = max(0, cur - 1)
                st.rerun()
        with col4:
            if st.button("+1", key=f"add1_{player}_{game['name']}"):
                st.session_state.scores[player][game["name"]] = min(game["max"], cur + 1)
                st.rerun()
        with col5:
            if st.button("+5", key=f"add5_{player}_{game['name']}"):
                st.session_state.scores[player][game["name"]] = min(game["max"], cur + 5)
                st.rerun()

    st.divider()
    st.subheader("📊 Current Standings")
    for i, p in enumerate(ranked()):
        medal = MEDALS[i] if i < 3 else f"{i+1}."
        st.markdown(f"{medal} **{p}** — {total(p)} pts")

    st.divider()
    if st.button("🏆 See Final Results!", use_container_width=True, type="primary"):
        st.session_state.phase = "results"
        st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
# RESULTS PHASE
# ═══════════════════════════════════════════════════════════════════════════
elif st.session_state.phase == "results":
    st.title("🏆 Final Results")

    rank_labels = [
        "MVP Champion", "All-Star", "Rising Star",
        "Elite Player", "Elite Player", "Elite Player",
        "Team Spirit", "Team Spirit", "Team Spirit"
    ]
    max_total = sum(g["max"] for g in st.session_state.games)

    for i, p in enumerate(ranked()):
        medal = MEDALS[i] if i < 3 else f"{i+1}."
        label = rank_labels[i] if i < len(rank_labels) else ""
        pts = total(p)

        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"## {medal} {p}")
                st.caption(f"🏅 {label}")
                # Per-game breakdown
                breakdown = "  |  ".join(
                    f"{g['name']}: **{st.session_state.scores[p].get(g['name'], 0)}**"
                    for g in st.session_state.games
                )
                st.markdown(breakdown)
            with col2:
                st.metric("Score", f"{pts} / {max_total}")
        st.divider()

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Back to Scoring", use_container_width=True):
            st.session_state.phase = "scoring"
            st.rerun()
    with col2:
        if st.button("🔄 New Session", use_container_width=True):
            for key in ["scores", "phase", "teams", "active_game"]:
                del st.session_state[key]
            st.rerun()
