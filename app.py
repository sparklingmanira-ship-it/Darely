import streamlit as st
import json
import os
from datetime import datetime, date
from PIL import Image

# --- CONFIGURATION & STYLING ---
# 1. Safely load the logo image
logo_path = "logo.png" # Or "watermarked_img_8545834426668466229.png"
if os.path.exists(logo_path):
    logo_img = Image.open(logo_path)
    st.set_page_config(page_title="ChallengeMe", page_icon=logo_img, layout="centered")
else:
    logo_img = None
    st.set_page_config(page_title="ChallengeMe", page_icon="🎯", layout="centered")
    st.warning("Logo file not found. Please ensure the image is uploaded.")


st.set_page_config(
    page_title="ChallengeMe - Daily Pick a Challenge", 
    page_icon=logo_img,  # Set logo as browser icon
    layout="centered"
)

# Custom CSS for mobile-like appearance and logo placement
st.markdown("""
    <style>
    /* Center the logo */
    [data-testid="stImage"] {
        display: block;
        margin-left: auto;
        margin-right: auto;
        width: 50%; /* Adjust size as needed */
    }
    .stButton>button { width: 100%; border-radius: 20px; font-weight: bold; }
    .challenge-card { background-color: #f0f2f6; padding: 15px; border-radius: 10px; margin-bottom: 10px; }
    .category-badge { padding: 3px 8px; border-radius: 10px; font-size: 0.8em; font-weight: bold; }
    .cat-fitness { background-color: #ffcccc; color: #cc0000; }
    .cat-mind { background-color: #cce5ff; color: #004085; }
    .cat-money { background-color: #d4edda; color: #155724; }
    .cat-creative { background-color: #e2e3e5; color: #383d41; }
    </style>
""", unsafe_allow_html=True)

# --- DATA MANAGEMENT ---
DATA_FILE = "challenge_data.json"

DEFAULT_CHALLENGES = [
    {"id": 1, "title": "Do 50 Pushups", "category": "Fitness", "points": 10},
    {"id": 2, "title": "Meditate for 10 minutes", "category": "Mind", "points": 10},
    {"id": 3, "title": "Transfer $5 to savings", "category": "Money", "points": 15},
    {"id": 4, "title": "Sketch something on your desk", "category": "Creative", "points": 20},
]

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {
        "user": {"points": 0, "streak": 0, "last_active": str(date.today())},
        "completed_today": [],
        "custom_challenges": []
    }

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

if "db" not in st.session_state:
    st.session_state.db = load_data()

# Update streak logic
today_str = str(date.today())
last_active = st.session_state.db["user"]["last_active"]
if today_str != last_active:
    last_active_date = datetime.strptime(last_active, "%Y-%m-%d").date()
    if (date.today() - last_active_date).days > 1:
        st.session_state.db["user"]["streak"] = 0
    else:
        st.session_state.db["user"]["streak"] += 1
    
    st.session_state.db["user"]["last_active"] = today_str
    st.session_state.db["completed_today"] = [] # Reset daily completions
    save_data(st.session_state.db)

# --- HELPER FUNCTIONS ---
def get_badge_class(category):
    mapping = {"Fitness": "cat-fitness", "Mind": "cat-mind", "Money": "cat-money", "Creative": "cat-creative"}
    return mapping.get(category, "cat-creative")

def complete_challenge(c_id, points):
    if c_id not in st.session_state.db["completed_today"]:
        st.session_state.db["completed_today"].append(c_id)
        st.session_state.db["user"]["points"] += points
        save_data(st.session_state.db)
        st.toast(f"Challenge completed! +{points} pts 🎉")

# --- UI HEADER ---
# Display the logo centered at the top
st.image(logo_img, use_column_width=False, width=150) # Set width appropriate for mobile header

# Mobile-friendly tab navigation
tab1, tab2, tab3, tab4 = st.tabs(["🏠 Feed", "➕ Create", "🏆 Leader", "👤 Profile"])

# --- TAB 1: FEED ---
with tab1:
    st.subheader("Today's Challenges")
    
    all_challenges = DEFAULT_CHALLENGES + st.session_state.db["custom_challenges"]
    
    for c in all_challenges:
        is_completed = c["id"] in st.session_state.db["completed_today"]
        badge = get_badge_class(c["category"])
        
        st.markdown(f"""
        <div class="challenge-card">
            <h4>{c['title']}</h4>
            <span class="category-badge {badge}">{c['category']}</span> 
            <span style="float: right; font-weight: bold;">💎 {c['points']} pts</span>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns([3, 1])
        with col1:
            if is_completed:
                st.success("✅ Completed")
            else:
                if st.button(f"Complete", key=f"btn_{c['id']}"):
                    complete_challenge(c['id'], c['points'])
                    st.rerun()
        with col2:
            # Simulated share functionality
            if st.button("↗️", key=f"share_{c['id']}"):
                st.toast("Link copied to clipboard!")
        st.write("---")

# --- TAB 2: CREATE ---
with tab2:
    st.subheader("Create a Challenge")
    with st.form("create_form"):
        new_title = st.text_input("Challenge Title", placeholder="E.g., Read 10 pages of a book")
        new_category = st.selectbox("Category", ["Fitness", "Mind", "Money", "Creative"])
        new_points = st.slider("Points", min_value=5, max_value=50, step=5)
        
        submitted = st.form_submit_button("Add Challenge")
        if submitted and new_title:
            new_id = len(DEFAULT_CHALLENGES) + len(st.session_state.db["custom_challenges"]) + 1
            st.session_state.db["custom_challenges"].append({
                "id": new_id,
                "title": new_title,
                "category": new_category,
                "points": new_points
            })
            save_data(st.session_state.db)
            st.success("Challenge created successfully!")

# --- TAB 3: LEADERBOARD ---
with tab3:
    st.subheader("Global Leaderboard")
    
    leaderboard = [
        {"name": "Alex", "points": 450},
        {"name": "Sam", "points": 320},
        {"name": "You", "points": st.session_state.db["user"]["points"]},
        {"name": "Jordan", "points": 110},
    ]
    
    leaderboard = sorted(leaderboard, key=lambda x: x["points"], reverse=True)
    
    for i, user in enumerate(leaderboard):
        medal = "🥇" if i == 0 else "🥈" if i == 1 else "🥉" if i == 2 else "👤"
        bold_start = "**" if user["name"] == "You" else ""
        bold_end = "**" if user["name"] == "You" else ""
        
        st.markdown(f"### {medal} {bold_start}{user['name']}{bold_end}")
        st.progress(min(user["points"] / 500.0, 1.0))
        st.caption(f"{user['points']} points")
        st.write("---")

# --- TAB 4: PROFILE ---
with tab4:
    st.subheader("Your Profile")
    
    col1, col2 = st.columns(2)
    col1.metric("🔥 Streak", f"{st.session_state.db['user']['streak']} Days")
    col2.metric("💎 Total Points", st.session_state.db["user"]["points"])
    
    st.write("### Lifetime Stats")
    completed_count = len(st.session_state.db.get("completed_today", []))
    custom_count = len(st.session_state.db.get("custom_challenges", []))
    
    st.write(f"- **Challenges completed today:** {completed_count}")
    st.write(f"- **Custom challenges created:** {custom_count}")
    
    if st.button("Reset Progress"):
        os.remove(DATA_FILE)
        st.session_state.clear()
        st.rerun()
