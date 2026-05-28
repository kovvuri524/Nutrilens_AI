import streamlit as st
st.set_page_config(page_title="AI Food Health System", page_icon="🍽️", layout="wide")

import os, warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ["TF_ENABLE_ONEDNN_OPTS"] = "0"
warnings.filterwarnings("ignore")

import tensorflow as tf
import numpy as np
import pandas as pd
from PIL import Image
import pickle
import datetime
import matplotlib.pyplot as plt
import requests
import sqlite3
import hashlib
import altair as alt 
from fpdf import FPDF
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors
import tempfile
from tensorflow.keras.applications.efficientnet import preprocess_input

# ---------------- DATABASE ----------------
conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT PRIMARY KEY,
    password TEXT,
    age INTEGER,
    weight REAL,
    height REAL,
    target_calories REAL
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS history (
    username TEXT,
    food TEXT,
    calories REAL,
    time TEXT
)
""")

conn.commit()

# ---------------- UTIL ----------------
def to_float(x):
    try:
        return float(x)
    except:
        return 0.0

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

# ---------------- AUTH ----------------
def register_user(username, password):
    c.execute("INSERT INTO users VALUES (?,?,?,?,?,?)",
              (username, hash_password(password), None, None, None, None))
    conn.commit()

def login_user(username, password):
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (username, hash_password(password)))
    return c.fetchone()

# ---------------- SESSION ----------------
for k, v in {
    "logged_in": False,
    "username": None,
    "user": {},
    "history": [],
    "force_profile": False,
    "last_date": str(datetime.date.today())
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

if "week_start" not in st.session_state:
    st.session_state.week_start = datetime.date.today()

if (datetime.date.today() - st.session_state.week_start).days >= 7:
    st.session_state.history = []
    st.session_state.week_start = datetime.date.today()


# ---------------- LOGIN ----------------

import streamlit as st
import datetime

# ---------------- SAFE INIT ----------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "history" not in st.session_state:
    st.session_state.history = []

# ---------------- STYLING ----------------
st.markdown("""
    <style>
    div.stButton > button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
    }

    div[data-testid="stForm"] {
        border-radius: 15px;
    }
    </style>
""", unsafe_allow_html=True)

# ---------------- LOGIN PAGE ----------------
if not st.session_state.logged_in:

    # Center box
    _, col2, _ = st.columns([1, 2, 1])

    with col2:
        with st.container(border=True):

            st.markdown("### 🔐 Login / Register")

            # Toggle mode
            option = st.selectbox(
                "Choose",
                ["Login", "Register"],
                key="auth_mode"
            )

            # Inputs
            u = st.text_input("Username", placeholder="JohnDoe", key="user_input")
            p = st.text_input("Password", type="password", placeholder="********", key="pass_input")

            st.write("")

            # ---------------- LOGIN ----------------
            if option == "Login":

                if st.button("Login", use_container_width=True):

                    user = login_user(u, p)

                    if user:
                        st.session_state.logged_in = True
                        st.session_state.username = u

                        # ---------------- USER DATA ----------------
                        st.session_state.user = {
                            "age": user[2],
                            "weight": to_float(user[3]),
                            "height": to_float(user[4]),
                            "target_calories": to_float(user[5])
                        }

                        # ---------------- FIXED HISTORY LOADING ----------------
                        c.execute(
                            "SELECT food, calories, time FROM history WHERE username=?",
                            (u,)
                        )
                        rows = c.fetchall()

                        st.session_state.history = [
                            {
                                "Food": r[0],
                                "Calories": float(r[1]),
                                "Time": datetime.datetime.fromisoformat(r[2])
                            }
                            for r in rows
                        ] if rows else []

                        st.success("Login successful 🚀")
                        st.rerun()

                    else:
                        st.error("Invalid login ❌")

            # ---------------- REGISTER ----------------
            else:

                if st.button("Register", use_container_width=True):

                    try:
                        register_user(u, p)
                        st.success("Account created 🎉 Switch to Login")
                    except:
                        st.error("User already exists ❌")

    st.stop()
# ---------------- NAV ----------------
# ---------------- CUSTOM SIDEBAR NAV ----------------
with st.sidebar:

    st.markdown("""
    <style>
    .profile-box {
        background: linear-gradient(135deg, #6a5acd, #483d8b);
        color: white;
        padding: 15px;
        border-radius: 12px;
        text-align: center;
        margin-bottom: 20px;
    }

    .profile-img {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        margin-bottom: 10px;
    }

    div.stButton > button {
        text-align: left;
        padding: 12px;
        border-radius: 10px;
        margin-bottom: 6px;
        font-weight: 500;
    }

    div.stButton > button:hover {
        background-color: #f0f0f0;
    }
    </style>
    """, unsafe_allow_html=True)

    # -------- PROFILE CARD --------
    st.markdown(f"""
    <div class="profile-box">
        <img src="https://cdn-icons-png.flaticon.com/512/3135/3135715.png" class="profile-img">
        <div><b>{st.session_state.username}</b></div>
        <div style="font-size:12px;">AI Food System</div>
    </div>
    """, unsafe_allow_html=True)

    # -------- MENU --------
    if "menu" not in st.session_state:
        st.session_state.menu = "Home"

    if st.button("🏠 Home", use_container_width=True):
        st.session_state.menu = "Home"
        st.rerun()

    if st.button("📊 Tracker", use_container_width=True):
        st.session_state.menu = "Tracker"
        st.rerun()

    if st.button("🧠 Healthy AI", use_container_width=True):
        st.session_state.menu = "Healthy AI"
        st.rerun()

    if st.button("🥗 Diet Plan", use_container_width=True):
        st.session_state.menu = "Diet Plan"
        st.rerun()

    if st.button("👤 Profile", use_container_width=True):
        st.session_state.menu = "Profile"
        st.rerun()

    st.markdown("---")

    # -------- LOGOUT --------
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.clear()
        st.rerun()

# 👉 THIS decides page
page = st.session_state.menu
# # ---------------- MODEL ----------------


model = tf.keras.models.load_model("Food100_Final.h5", compile=False)

with open("label.pkl","rb") as f:
    labels_dict = pickle.load(f)

# Auto label fix
labels = labels_dict if isinstance(list(labels_dict.keys())[0], int) else {v:k for k,v in labels_dict.items()}

# ---------------- EXCEL ----------------
df = pd.read_excel("food_nutrition.xlsx")

# Normalize food column
df["Food"] = df["Food"].astype(str).str.strip().str.lower().str.replace(" ", "_")

# ---------------- OLLAMA (FINAL FIX) ----------------
def ask_ollama(prompt):
    try:
        system_prompt = """
        You are a professional nutritionist.

        Give detailed, structured answers:
        - Explanation
        - Benefits
        - Risks
        - Tips

        Minimum 6-8 lines.
        """

        res = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": "llama3",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                "stream": False,
                "keep_alive": "5m"   # 🔥 IMPORTANT
            },
            timeout=180   # 🔥 increased
        )

        return res.json()["message"]["content"]

    except Exception as e:
        return f"⚠️ Error: {e}"

# ---------------- PREDICT ----------------

def predict_food(img):
    img = img.resize((224,224))
    img = preprocess_input(np.array(img))
    img = np.expand_dims(img,0)

    pred = model.predict(img)
    index = np.argmax(pred)

    return labels[index], float(np.max(pred))*100




def safe_pdf_write(pdf, text, line_height=7):
    import textwrap

    if not text:
        return

    # Convert safely to supported encoding
    text = str(text)

    text = (
        text
        .replace("•", "-")
        .replace("—", "-")
        .replace("–", "-")
        .replace("’", "'")
        .replace("“", '"')
        .replace("”", '"')
        .replace("₹", "Rs")
        .replace("🔥", "")
        .replace("✅", "")
        .replace("⚠️", "")
        .replace("🚨", "")
        .replace("📊", "")
        .replace("🧠", "")
        .replace("👉", "")
    )

    # remove unsupported unicode
    text = (
        text
        .encode("latin-1", "ignore")
        .decode("latin-1")
    )

    # remove tabs and strange spacing
    text = text.replace("\t", " ")
    text = " ".join(text.split())

    if not text.strip():
        return

    # VERY IMPORTANT FIX:
    # Use smaller safe chunks
    wrapped_lines = textwrap.wrap(
        text,
        width=70,   # smaller width = safer
        break_long_words=True,
        break_on_hyphens=True
    )

    if not wrapped_lines:
        return

    for line in wrapped_lines:
        line = line.strip()

        if not line:
            continue

        try:
            pdf.multi_cell(
                190,          # fixed width
                line_height,
                txt=line,
                border=0
            )

        except:
            # final protection against crash
            safe_line = line[:60]

            if safe_line.strip():
                pdf.multi_cell(
                    190,
                    line_height,
                    txt=safe_line,
                    border=0
                )
# # =========================================================
# # HOME
# # =========================================================
if page == "Home":

    st.title("🍽️ AI Food Analyzer")

    # ================= MODERN UI STYLING =================
    st.markdown("""
    <style>
    .main-card {
        padding: 18px;
        border-radius: 16px;
        background: #ffffff;
        border: 1px solid #eeeeee;
        box-shadow: 0 4px 10px rgba(0,0,0,0.04);
        margin-bottom: 15px;
    }

    .status-good {
        background: #e8fff0;
        padding: 14px;
        border-radius: 14px;
        border-left: 5px solid #22c55e;
    }

    .status-bad {
        background: #fff1f1;
        padding: 14px;
        border-radius: 14px;
        border-left: 5px solid #ef4444;
    }

    .status-mid {
        background: #fff8e8;
        padding: 14px;
        border-radius: 14px;
        border-left: 5px solid #f59e0b;
    }

    div.stButton > button {
        width: 100%;
        border-radius: 12px;
        height: 3em;
        font-weight: 600;
    }

    div[data-baseweb="radio"] {
        background: #fafafa;
        padding: 10px;
        border-radius: 12px;
    }
    </style>
    """, unsafe_allow_html=True)

    # ================= HISTORY =================
    history_df = pd.DataFrame(st.session_state.history)

    total_today = 0
    today = datetime.date.today()

    if not history_df.empty:
        history_df["Date"] = pd.to_datetime(history_df["Time"]).dt.date
        total_today = history_df[
            history_df["Date"] == today
        ]["Calories"].sum()

    goal = st.session_state.user.get(
        "target_calories",
        2000
    )

    # ================= DASHBOARD CARDS =================
    st.subheader("📊 Today's Dashboard")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "🔥 Calories Today",
            f"{total_today:.0f}"
        )

    with col2:
        st.metric(
            "🎯 Daily Goal",
            f"{goal:.0f}"
        )

    st.progress(min(total_today / goal, 1.0))

    # ================= STATUS BOX =================
    if total_today > goal:
        st.markdown(f"""
        <div class="status-bad">
        🚨 <b>Overeating Alert</b><br>
        {total_today:.0f}/{goal:.0f} kcal consumed
        </div>
        """, unsafe_allow_html=True)

    elif total_today < goal * 0.6:
        st.markdown(f"""
        <div class="status-mid">
        ⚠️ <b>Low Intake Warning</b><br>
        {total_today:.0f}/{goal:.0f} kcal consumed
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div class="status-good">
        ✅ <b>Balanced Diet</b><br>
        {total_today:.0f}/{goal:.0f} kcal consumed
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ================= DAILY SUGGESTION =================
    st.subheader("📅 Smart Daily Suggestion")

    if total_today > goal:
        st.info("👉 Reduce fried food, sugar and late-night meals")

    elif total_today < goal * 0.6:
        st.info("👉 Add protein, healthy carbs and fruits")

    else:
        st.info("👉 Great balance today — keep maintaining 👍")

    st.divider()

    # =====================================================
    # FOOD DETECTION SECTION
    # =====================================================

    st.subheader("🍽️ Food Detection")

    option = st.radio(
        "Choose how you want to detect food",
        ["📸 Upload Food Image", "📝 Enter Food Name"],
        horizontal=True
    )

    st.divider()

    # =====================================================
    # OPTION 1 → IMAGE UPLOAD
    # =====================================================

    if option == "📸 Upload Food Image":

        file = st.file_uploader(
            "Upload your food image",
            type=["jpg", "jpeg", "png"]
        )

        # NEW → portion + quantity for image upload
        col_p1, col_p2 = st.columns(2)

        with col_p1:
            portion_size = st.selectbox(
                "Portion Size",
                ["Small", "Medium", "Large"]
            )

        with col_p2:
            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=10,
                value=1,
                step=1
            )

        if file:
            img = Image.open(file).convert("RGB")

            col_img, col_result = st.columns([1.2, 1])

            # ---------- LEFT : IMAGE ----------
            with col_img:
                st.image(
                    img,
                    use_container_width=True
                )

            # ---------- RIGHT : RESULT ----------
            with col_result:
                label, conf = predict_food(img)

                label_clean = (
                    label.strip()
                    .lower()
                    .replace(" ", "_")
                )

                row = df[df["Food"] == label_clean]

                st.success(f"🍽️ {label}")
                st.caption(
                    f"Prediction Confidence: {conf:.2f}%"
                )

                if row.empty:
                    st.error(
                        "❌ Food not found in nutrition database"
                    )

                else:
                    base_calories = float(
                        row.iloc[0]["Calories"]
                    )

                    carbs = pd.to_numeric(
                        row.iloc[0].get("Carbs (g)", 0),
                        errors="coerce"
                    )

                    protein = pd.to_numeric(
                        row.iloc[0].get("Protein (g)", 0),
                        errors="coerce"
                    )

                    fats = pd.to_numeric(
                        row.iloc[0].get("Fats (g)", 0),
                        errors="coerce"
                    )

                    # portion multiplier
                    portion_map = {
                        "Small": 0.75,
                        "Medium": 1.0,
                        "Large": 1.5
                    }

                    multiplier = portion_map[portion_size] * quantity

                    calories = base_calories * multiplier
                    carbs = carbs * multiplier
                    protein = protein * multiplier
                    fats = fats * multiplier

                    st.metric(
                        "🔥 Calories",
                        f"{calories:.0f} kcal"
                    )

                    fig, ax = plt.subplots(
                        figsize=(3.5, 3.5)
                    )

                    wedges, texts, autotexts = ax.pie(
                        [carbs, protein, fats],
                        autopct="%1.0f%%",
                        startangle=90
                    )

                    ax.legend(
                        wedges,
                        ["Carbs", "Protein", "Fats"],
                        loc="upper center",
                        bbox_to_anchor=(0.5, -0.1),
                        ncol=3,
                        frameon=False
                    )

                    ax.set_title("Macro Split")
                    plt.tight_layout()
                    st.pyplot(fig)

                    # SAVE HISTORY
                    entry = {
                        "Food": label,
                        "Calories": calories,
                        "Time": datetime.datetime.now()
                    }

                    st.session_state.history.append(entry)

                    c.execute(
                        "INSERT INTO history VALUES (?,?,?,?)",
                        (
                            st.session_state.username,
                            label,
                            calories,
                            entry["Time"].isoformat()
                        )
                    )
                    conn.commit()

    # =====================================================
    # OPTION 2 → MANUAL FOOD ENTRY
    # =====================================================

    else:

        manual_food = st.text_input(
            "Enter food name",
            placeholder="Example: Biryani, Dosa, Idli, Paneer Butter Masala"
        )

        # NEW → portion + quantity for manual input
        col_p1, col_p2 = st.columns(2)

        with col_p1:
            portion_size = st.selectbox(
                "Portion Size",
                ["Small", "Medium", "Large"],
                key="manual_portion"
            )

        with col_p2:
            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=10,
                value=1,
                step=1,
                key="manual_quantity"
            )

        if st.button("🔍 Analyze Food"):

            if manual_food.strip() == "":
                st.warning(
                    "Please enter a food name"
                )

            else:
                food_clean = (
                    manual_food.strip()
                    .lower()
                    .replace(" ", "_")
                )

                row = df[df["Food"] == food_clean]

                if row.empty:
                    st.error(
                        "❌ Food not found in nutrition database"
                    )

                else:
                    base_calories = float(
                        row.iloc[0]["Calories"]
                    )

                    carbs = pd.to_numeric(
                        row.iloc[0].get("Carbs (g)", 0),
                        errors="coerce"
                    )

                    protein = pd.to_numeric(
                        row.iloc[0].get("Protein (g)", 0),
                        errors="coerce"
                    )

                    fats = pd.to_numeric(
                        row.iloc[0].get("Fats (g)", 0),
                        errors="coerce"
                    )

                    # portion multiplier
                    portion_map = {
                        "Small": 0.75,
                        "Medium": 1.0,
                        "Large": 1.5
                    }

                    multiplier = portion_map[portion_size] * quantity

                    calories = base_calories * multiplier
                    carbs = carbs * multiplier
                    protein = protein * multiplier
                    fats = fats * multiplier

                    st.success(
                        f"🍽️ {manual_food.title()}"
                    )

                    col1, col2 = st.columns([1, 1])

                    with col1:
                        st.metric(
                            "🔥 Calories",
                            f"{calories:.0f} kcal"
                        )

                        st.metric(
                            "🍞 Carbs",
                            f"{carbs:.1f} g"
                        )

                        st.metric(
                            "🥩 Protein",
                            f"{protein:.1f} g"
                        )

                        st.metric(
                            "🧈 Fats",
                            f"{fats:.1f} g"
                        )

                    with col2:
                        fig, ax = plt.subplots(
                            figsize=(4, 4)
                        )

                        wedges, texts, autotexts = ax.pie(
                            [carbs, protein, fats],
                            autopct="%1.0f%%",
                            startangle=90
                        )

                        ax.legend(
                            wedges,
                            ["Carbs", "Protein", "Fats"],
                            loc="upper center",
                            bbox_to_anchor=(0.5, -0.1),
                            ncol=3,
                            frameon=False
                        )

                        ax.set_title(
                            "Macros Breakdown"
                        )

                        plt.tight_layout()
                        st.pyplot(fig)

                    # SAVE HISTORY
                    entry = {
                        "Food": manual_food.title(),
                        "Calories": calories,
                        "Time": datetime.datetime.now()
                    }

                    st.session_state.history.append(
                        entry
                    )

                    c.execute(
                        "INSERT INTO history VALUES (?,?,?,?)",
                        (
                            st.session_state.username,
                            manual_food.title(),
                            calories,
                            entry["Time"].isoformat()
                        )
                    )

                    conn.commit()
# =========================================================
# TRACKER
# =========================================================

elif page == "Tracker":
    st.title("📊 Health Dashboard")

    # import datetime
    # import tempfile
    # from fpdf import FPDF

    # =====================================
    # HISTORY LOAD
    # =====================================

    dfh = pd.DataFrame(
        st.session_state.get("history", [])
    )

    if dfh.empty:
        st.warning("⚠️ No data yet. Start tracking your meals!")

    else:
        # =====================================
        # DATA PROCESSING
        # =====================================

        dfh["Time"] = pd.to_datetime(
            dfh["Time"],
            errors="coerce"
        )

        dfh = dfh.dropna(subset=["Time"])

        dfh["Date Only"] = dfh["Time"].dt.date
        dfh["HourMinute"] = dfh["Time"].dt.strftime("%H:%M")

        today = datetime.date.today()
        week_ago = today - datetime.timedelta(days=7)

        last7_df = dfh[
            dfh["Date Only"] >= week_ago
        ].copy()

        week_df = last7_df.copy()

        # =====================================
        # SUMMARY
        # =====================================

        st.subheader("📌 Summary")

        today_cal = dfh[
            dfh["Date Only"] == today
        ]["Calories"].sum()

        total_week = week_df["Calories"].sum()
        avg_week = total_week / 7 if total_week else 0

        goal = st.session_state.get(
            "user",
            {}
        ).get(
            "target_calories",
            2000
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "🔥 Today",
            f"{today_cal:.0f} kcal"
        )

        col2.metric(
            "📅 Weekly Total",
            f"{total_week:.0f} kcal"
        )

        col3.metric(
            "📊 Daily Avg",
            f"{avg_week:.0f} kcal"
        )

        st.divider()

        # =====================================
        # TODAY MEAL PATTERN GRAPH
        # =====================================

        st.subheader("⏰ Today Meal Pattern")

        today_df = dfh[
            dfh["Date Only"] == today
        ].copy()

        if not today_df.empty:

            time_chart_data = (
                today_df.groupby("HourMinute")["Calories"]
                .sum()
                .reset_index()
                .sort_values("HourMinute")
            )

            line_chart = (
                alt.Chart(time_chart_data)
                .mark_line(point=True)
                .encode(
                    x=alt.X(
                        "HourMinute:N",
                        title="Time"
                    ),
                    y=alt.Y(
                        "Calories:Q",
                        title="Calories"
                    ),
                    tooltip=[
                        "HourMinute",
                        "Calories"
                    ]
                )
                .properties(height=350)
            )

            st.altair_chart(
                line_chart,
                use_container_width=True
            )

        else:
            st.info("No meals logged today")

        st.divider()

        # =====================================
        # WEEKLY CALORIES GRAPH
        # =====================================

        st.subheader("📊 Weekly Calories")

        if not last7_df.empty:

            weekly_chart_data = (
                last7_df.groupby("Date Only")["Calories"]
                .sum()
                .reset_index()
            )

            weekly_chart_data["Day"] = pd.to_datetime(
                weekly_chart_data["Date Only"]
            ).dt.strftime("%d %b")

            weekly_bar_chart = (
                alt.Chart(weekly_chart_data)
                .mark_bar(size=45)
                .encode(
                    x=alt.X(
                        "Day:N",
                        title="Day"
                    ),
                    y=alt.Y(
                        "Calories:Q",
                        title="Calories"
                    ),
                    tooltip=[
                        "Day",
                        "Calories"
                    ]
                )
                .properties(height=350)
            )

            st.altair_chart(
                weekly_bar_chart,
                use_container_width=True
            )

            avg_week_chart = weekly_chart_data[
                "Calories"
            ].mean()

            if avg_week_chart > goal:
                st.error(
                    f"🚨 Overeating this week "
                    f"(Avg: {avg_week_chart:.0f} / Goal: {goal:.0f})"
                )

            elif avg_week_chart < goal * 0.6:
                st.warning(
                    f"⚠️ Under-eating this week "
                    f"(Avg: {avg_week_chart:.0f} / Goal: {goal:.0f})"
                )

            else:
                st.success(
                    "✅ Weekly intake is balanced"
                )

        else:
            st.info("No weekly data available")

        st.divider()

        # =====================================
        # AI WEEKLY REPORT
        # =====================================
          # ================= AI WEEKLY REPORT =================

        # ================= AI WEEKLY REPORT =================

        st.subheader("🧠 AI Weekly Health Report")
        dfh = pd.DataFrame(st.session_state.get("history", []))
        if not dfh.empty:
            dfh["Time"] = pd.to_datetime(dfh["Time"], errors="coerce")
            dfh = dfh.dropna(subset=["Time"])

            dfh["Date Only"] = dfh["Time"].dt.date

            today = datetime.date.today()
            week_ago = today - datetime.timedelta(days=7)

            week_df = dfh[dfh["Date Only"] >= week_ago].copy()

            goal = st.session_state.get("user", {}).get("target_calories", 2000)

            total_week = week_df["Calories"].sum()
            avg_week = total_week / 7 if total_week else 0

    # ================= BUTTON =================
        if st.button("📊 Generate Weekly AI Report"):
            if week_df.empty:
                st.warning("Not enough weekly data for analysis.")
                st.stop()

            with st.spinner("Analyzing your weekly diet..."):
                st.session_state.daily_data_dict = (
                week_df.groupby("Date Only")["Calories"]
                .sum()
                .to_dict()
            )

            daily_data_dict = st.session_state.daily_data_dict

            # ================= PROMPT =================
            prompt = f"""
You are an expert nutritionist AI.

Analyze the user's weekly food intake deeply.

User Details:
Daily calorie goal: {goal}
Weekly average calories: {avg_week:.0f}
Weekly total calories: {total_week:.0f}
Daily intake data: {daily_data_dict}

Generate:
1. Weekly Summary
2. Goal Comparison
3. Eating Pattern Detection
4. Risk Level
5. Possible Health Risks
6. 3 Personalized Improvements
7. 2 Smart Action Tips
8. Final Health Score out of 100
9. Final Conclusion

Avoid emojis and special symbols.
Avoid generic advice.
"""

            # ================= AI RESPONSE =================
            report = ask_ollama(prompt)

            st.success("✅ Weekly AI Report Generated")

            st.markdown(report)

            # ================= PDF GENERATION =================
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.enums import TA_CENTER
            from reportlab.lib import colors
            import tempfile

            pdf_path = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf").name

            doc = SimpleDocTemplate(
                pdf_path,
                pagesize=A4,
                rightMargin=40,
                leftMargin=40,
                topMargin=40,
                bottomMargin=30
            )

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "Title",
                fontSize=20,
                leading=24,
                alignment=TA_CENTER,
                spaceAfter=15,
                textColor=colors.black
            )

            heading_style = ParagraphStyle(
                "Heading",
                fontSize=13,
                leading=16,
                spaceBefore=10,
                spaceAfter=6,
                textColor=colors.darkblue,
                fontName="Helvetica-Bold"
            )

            body_style = ParagraphStyle(
                "Body",
                fontSize=11,
                leading=15,
                spaceAfter=8
            )

            content = []

            # ================= TITLE =================
            content.append(Paragraph("Weekly Health Report", title_style))
            content.append(Spacer(1, 10))

            # ================= SUMMARY =================
            summary = f"""
            <b>User Summary</b><br/>
            Daily Goal: {goal:.0f} kcal<br/>
            Weekly Average: {avg_week:.0f} kcal<br/>
            Weekly Total: {total_week:.0f} kcal
            """

            content.append(Paragraph(summary, body_style))
            content.append(Spacer(1, 10))

            # ================= SECTION DETECTION =================
            sections = [
                "Weekly Summary",
                "Goal Comparison",
                "Eating Pattern Detection",
                "Risk Level",
                "Possible Health Risks",
                "Personalized Improvements",
                "Smart Action Tips",
                "Final Health Score",
                "Final Conclusion"
            ]

            for line in report.split("\n"):
                line = line.strip()

                if not line:
                    continue

                is_heading = any(sec.lower() in line.lower() for sec in sections)

                if is_heading:
                    content.append(Paragraph(line, heading_style))
                else:
                    content.append(Paragraph(line, body_style))

            # ================= FOOTER =================
            content.append(Spacer(1, 20))
            content.append(
                Paragraph(
                    "Generated by AI Food Analyzer - Smart Nutrition System",
                    ParagraphStyle(
                        "Footer",
                        fontSize=9,
                        alignment=TA_CENTER,
                        textColor=colors.grey
                    )
                )
            )

            doc.build(content)

            # ================= DOWNLOAD =================
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="📥 Download Weekly Report PDF",
                    data=f,
                    file_name="weekly_health_report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

        else:
            st.info("Not enough data for weekly analysis")


         

        # =====================================
        # MEAL HISTORY TABLE
        # =====================================

        st.subheader("📋 Meal History")

        dfh_display = dfh[
            ["Date Only", "Food", "Calories"]
        ].copy()

        dfh_display.columns = [
            "Date",
            "Meal Item",
            "Calories"
        ]

        dfh_display["Calories"] = (
            dfh_display["Calories"]
            .astype(float)
            .round(0)
            .astype(int)
            .astype(str)
            + " kcal"
        )

        st.dataframe(
            dfh_display.sort_values(
                by="Date",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )
# # =========================================================
# HEALTHY AI
# =========================================================


elif page == "Healthy AI":

    st.title("🧠 AI Health Assistant")


    # ================= CHAT =================
    st.subheader("🤖 Ask Health Questions")

    # CHAT STATE
    if "health_chat" not in st.session_state:
        st.session_state.health_chat = []

    # DISPLAY CHAT
    for msg in st.session_state.health_chat:
        role, content = msg
        with st.chat_message(role):
            st.write(content)

    # INPUT
    user_input = st.chat_input("💬 Ask about diet, fitness, calories...")

    # HANDLE MESSAGE
    if user_input:
        # User message
        st.session_state.health_chat.append(("user", user_input))

        with st.chat_message("user"):
            st.write(user_input)

        # AI response
        with st.chat_message("assistant"):
            with st.spinner("🧠 Thinking..."):
                prompt = f"You are a professional nutritionist. Answer simply:\n{user_input}"
                response = ask_ollama(prompt)
                st.write(response)

        st.session_state.health_chat.append(("assistant", response))
# =========================================================
# DIET PLAN
# =========================================================

elif page == "Diet Plan":

    st.title("🥗 Smart Adaptive Diet Plan")

    # ---------------- USER DATA ----------------
    user = st.session_state.get("user", {})
    goal_cal = user.get("target_calories", 2000)

    history_df = pd.DataFrame(st.session_state.history)

    # ================= SESSION FIX (ADDED) =================
    if "diet_plan" not in st.session_state:
        st.session_state.diet_plan = None

    # ---------------- DEFAULTS ----------------
    today_cal = 0
    yesterday_cal = 0
    avg_week = 0
    trend = "No Data"
    target = goal_cal

    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)
    week_ago = today - datetime.timedelta(days=7)

    if not history_df.empty:

        history_df["Date"] = pd.to_datetime(history_df["Time"]).dt.date

        # ---------------- DAILY TOTALS ----------------
        daily_totals = history_df.groupby("Date")["Calories"].sum()

        # ---------------- TODAY / YESTERDAY ----------------
        today_cal = daily_totals.get(today, 0)
        yesterday_cal = daily_totals.get(yesterday, 0)

        # ---------------- WEEK DATA ----------------
        week_data = daily_totals[daily_totals.index >= week_ago]

        if not week_data.empty:
            avg_week = week_data.mean()

        # ---------------- TREND DETECTION ----------------
        if len(week_data) >= 3:
            recent = list(week_data.tail(3))

            if all(x > goal_cal for x in recent):
                trend = "Consistently Overeating"
            elif all(x < goal_cal * 0.7 for x in recent):
                trend = "Consistently Undereating"
            else:
                trend = "Fluctuating"

        # ---------------- SMART TARGET ----------------
        if yesterday_cal > goal_cal:
            target = goal_cal - 300
        elif yesterday_cal < goal_cal * 0.7:
            target = goal_cal + 300
        else:
            target = goal_cal

    # ---------------- SAFE DISPLAY ----------------
    yesterday_display = f"{yesterday_cal:.0f}" if yesterday_cal else "0"

    # ================= METRICS =================
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("🎯 Base Goal", f"{goal_cal:.0f} kcal")
    col2.metric("📊 Today", f"{today_cal:.0f} kcal")
    col3.metric("📅 Yesterday", f"{yesterday_display} kcal")
    col4.metric("📈 Weekly Avg", f"{avg_week:.0f} kcal")

    st.divider()

    # ================= STATUS =================
    if trend != "No Data":

        if "Overeating" in trend:
            st.error(f"🚨 {trend} — Reduce calorie intake")
        elif "Undereating" in trend:
            st.warning(f"⚠️ {trend} — Increase nutrition")
        else:
            st.info(f"📊 {trend} — Maintain balance")

    # ================= TARGET BOX =================
    if target < goal_cal:
        st.markdown(f"""
        <div style="padding:15px;border-radius:10px;background:#ffe6e6">
        🔻 <b>Calorie Reduction Day</b><br>
        Yesterday was high ({yesterday_display} kcal)<br>
        👉 Target Today: <b>{target:.0f} kcal</b>
        </div>
        """, unsafe_allow_html=True)

    elif target > goal_cal:
        st.markdown(f"""
        <div style="padding:15px;border-radius:10px;background:#e6f7ff">
        🔺 <b>Recovery Nutrition Day</b><br>
        Yesterday was low ({yesterday_display} kcal)<br>
        👉 Target Today: <b>{target:.0f} kcal</b>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div style="padding:15px;border-radius:10px;background:#e6ffe6">
        ✅ <b>Balanced Day</b><br>
        👉 Maintain around <b>{target:.0f} kcal</b>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ================= GENERATE BUTTON =================
    colA, colB, colC = st.columns([1,2,1])

    with colB:
        generate = st.button("🍽️ Generate Smart Diet Plan", use_container_width=True, key="diet_btn")

    # ================= AI PLAN =================
    if generate:

        prompt = f"""
You are a professional Indian nutritionist.

User Data:
- Base calorie goal: {goal_cal}
- Target for today: {target}
- Today intake: {today_cal}
- Yesterday intake: {yesterday_cal}
- Weekly average: {avg_week}
- Trend: {trend}

Rules:
- If yesterday was high → give light meals
- If yesterday was low → give nutrient-rich meals
- If trend is overeating → reduce fats/sugar
- If trend is undereating → add protein + carbs
- Keep meals practical and Indian
- Avoid combining roti + rice
- Ensure protein in every meal
- Keep dinner lighter than lunch

Generate:
1. Breakfast
2. Lunch
3. Dinner
4. Snacks
5. 2 health tips
6. 1 hydration tip
"""

        with st.spinner("🧠 Creating your adaptive diet plan..."):
            diet = ask_ollama(prompt)

        # ================= SAVE TO SESSION (FIX) =================
        st.session_state.diet_plan = diet

        st.success("✅ Your Smart Diet Plan")

    # ================= DISPLAY (FROM SESSION) =================
    if st.session_state.diet_plan:

        st.markdown(f"""
        <div style="padding:20px;border-radius:12px;background:#f9f9f9">
        {st.session_state.diet_plan}
        </div>
        """, unsafe_allow_html=True)

        if st.button("🗑️ Delete Plan", key="delete_plan"):
            st.session_state.diet_plan = None
            st.rerun()

    # else:
    #     st.info("Click Generate to create your diet plan")
# =========================================================
# PROFILE
# =========================================================
elif page == "Profile":
    st.title("👤 Your Profile")
    
    st.subheader(f"Welcome, {st.session_state.username} 👋")
    user = st.session_state.get("user", {})

    # ✅ Load existing values (important)
    age_default = int(user.get("age") or 18)
    weight_default = float(user.get("weight") or 50)
    height_default = float(user.get("height") or 150)

    # ---------------- UI ----------------
    col1, col2 = st.columns(2)

    with col1:
        age = st.number_input("Age", 10, 80, value=age_default)
        weight = st.number_input("Weight (kg)", value=weight_default)

    with col2:
        height = st.number_input("Height (cm)", value=height_default)
        gender = st.selectbox("Gender", ["Male", "Female"])

    st.divider()

    # ---------------- BMI LIVE ----------------
    if height > 0:
        bmi = weight / ((height / 100) ** 2)

        if bmi < 18.5:
            category = "Underweight"
        elif bmi < 25:
            category = "Normal"
        elif bmi < 30:
            category = "Overweight"
        else:
            category = "Obese"

        st.info(f"📊 BMI: {bmi:.1f} ({category})")

    # ---------------- SAVE ----------------
    if st.button("💾 Save Profile"):

        # BMR calculation
        if gender == "Male":
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161

        # Update session
        st.session_state.user = {
            "age": age,
            "weight": weight,
            "height": height,
            "target_calories": bmr
        }

        # Update DB
        c.execute("""
        UPDATE users 
        SET age=?, weight=?, height=?, target_calories=? 
        WHERE username=?
        """, (age, weight, height, bmr, st.session_state.username))

        conn.commit()

        st.success("✅ Profile Updated Successfully!")
        st.metric("🔥 Recommended Calories", f"{bmr:.0f} kcal")






