import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from modules.early_warning import render_early_warning
from modules.recovery_success_tracker import render_recovery_success_tracker
from modules.personalized_recovery_planner import render_recovery_planner
from pathlib import Path

from modules.anomaly_detection import render_anomaly_detection
from modules.recovery_pathway import render_recovery_pathway
from modules.faculty_dashboard import render_faculty_dashboard
from modules.intervention_effectiveness import render_intervention_effectiveness
from modules.academic_report_generator import render_academic_report_generator
from modules.authentication import render_login, logout_user, is_authenticated, get_user_role, get_username
from modules.database import render_database_dashboard

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Student Risk Prediction",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_PATH = Path("data/students.csv")

# =========================================================
# 2. AUTHENTICATION GATE
# =========================================================

if not is_authenticated():
    render_login()
    st.stop()

current_role = get_user_role()
current_username = get_username()

# Set Dashboard as the landing page once per authenticated session.
if not st.session_state.get("_post_login_landing_set", False):
    st.session_state.current_page = "Smart Dashboard"
    st.session_state.sidebar_page = "Smart Dashboard"
    st.session_state.nav_select = "Choose a module"
    st.session_state._post_login_landing_set = True

# =========================================================
# 2. LIGHT / DARK THEME
# =========================================================

NAVY = "#0B1F3A"
WHITE = "#FFFFFF"

if "app_theme" not in st.session_state:
    st.session_state.app_theme = "Light"

is_dark = st.session_state.app_theme == "Dark"
bg_color = NAVY if is_dark else WHITE
card_color = "#12243A" if is_dark else WHITE
sidebar_color = NAVY
text_color = WHITE if is_dark else NAVY
secondary_text = "#B8C4D6" if is_dark else "#53657D"
border_color = "#33465F" if is_dark else "#D7E0EA"
control_bg = "#142B45" if is_dark else WHITE
chart_template = "plotly_dark" if is_dark else "plotly_white"

st.markdown(f"""
<style>
:root {{ --navy: {NAVY}; --white: {WHITE}; --page-bg: {bg_color}; --page-text: {text_color}; --card-border: {border_color}; }}
/* Main page theme */
.stApp, [data-testid="stMain"], [data-testid="stMainBlockContainer"],
.main, .block-container {{ background: {bg_color} !important; color: {text_color} !important; }}
[data-testid="stMain"] h1, [data-testid="stMain"] h2, [data-testid="stMain"] h3,
[data-testid="stMain"] h4, [data-testid="stMain"] p, [data-testid="stMain"] label,
[data-testid="stMain"] span, [data-testid="stMain"] li,
[data-testid="stMain"] [data-testid="stWidgetLabel"],
[data-testid="stMain"] [data-testid="stMetricLabel"],
[data-testid="stMain"] [data-testid="stMetricValue"] {{ color: {text_color} !important; }}
/* Navy sidebar, white labels */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {{ background: {NAVY} !important; border-right: 1px solid {NAVY} !important; }}
[data-testid="stSidebar"] * {{ color: {WHITE} !important; }}
/* Stacked navigation radio labels */
[data-testid="stSidebar"] [role="radiogroup"] {{ display: flex !important; flex-direction: column !important; gap: 2px !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{ padding: 6px 8px !important; border-radius: 6px !important; }}
/* Metrics and data containers */
[data-testid="stMetric"] {{ background: {card_color} !important; border: 1px solid {border_color} !important; padding: 16px 18px !important; border-radius: 10px !important; box-shadow: none !important; }}
[data-testid="stMetricLabel"], [data-testid="stMetricValue"], [data-testid="stMetricDelta"] {{ color: {text_color} !important; }}
[data-testid="stDataFrame"], [data-testid="stTable"] {{ border: 1px solid {border_color} !important; border-radius: 8px !important; background: {card_color} !important; }}
/* Inputs/select boxes stay readable */
[data-testid="stMain"] input, [data-testid="stMain"] textarea, [data-testid="stMain"] select,
[data-testid="stMain"] [data-baseweb="select"] > div {{ background: {control_bg} !important; color: {text_color} !important; border: 1px solid {border_color} !important; }}
[data-testid="stMain"] input::placeholder, [data-testid="stMain"] textarea::placeholder {{ color: {NAVY} !important; opacity: 1 !important; }}
[data-baseweb="popover"], [data-baseweb="menu"], [data-baseweb="select"] ul,
[role="listbox"], [role="option"] {{ background: {control_bg} !important; color: {text_color} !important; }}
[data-baseweb="option"] *, [role="option"] * {{ color: {NAVY} !important; }}
[data-testid="stSidebar"] input, [data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="select"] > div {{ background: {control_bg} !important; color: {text_color} !important; border: 1px solid {WHITE} !important; }}
[data-testid="stSidebar"] [data-baseweb="popover"], [data-testid="stSidebar"] [role="listbox"],
[data-testid="stSidebar"] [role="option"] {{ background: {control_bg} !important; color: {text_color} !important; }}
[data-testid="stSidebar"] [role="option"] * {{ color: {NAVY} !important; }}
/* Buttons */
.stButton button, [data-testid="stDownloadButton"] button {{ background: {NAVY} !important; color: {WHITE} !important; border: 1px solid {NAVY} !important; border-radius: 8px !important; font-weight: 600 !important; }}
.stButton button *, [data-testid="stDownloadButton"] button * {{ color: {WHITE} !important; }}
hr {{ border-color: {border_color} !important; }}
/* Keep sidebar open */
[data-testid="stSidebarCollapseButton"], [data-testid="collapsedControl"] {{ display: none !important; }}
</style>
""", unsafe_allow_html=True)


# =========================================================
# 3. RISK COLORS & CALCULATIONS
# =========================================================

risk_colors = {
    "Low": "#0D9488",
    "Moderate": "#D97706",
    "High": "#F97316",
    "Critical": "#DC2626"
}

risk_order = ["Low", "Moderate", "High", "Critical"]


def calculate_risk(row):
    attendance = row["Attendance"]
    marks = row["Marks"]
    assignments = row["Assignments"]

    if attendance < 50 or marks < 35:
        return "Critical"
    elif attendance < 60 or marks < 50 or assignments < 50:
        return "High"
    elif attendance < 80 or marks < 75 or assignments < 75:
        return "Moderate"
    return "Low"


def calculate_risk_score(row):
    score = 0

    if row["Attendance"] < 50:
        score += 40
    elif row["Attendance"] < 60:
        score += 30
    elif row["Attendance"] < 75:
        score += 15

    if row["Marks"] < 35:
        score += 35
    elif row["Marks"] < 50:
        score += 25
    elif row["Marks"] < 65:
        score += 15

    if row["Assignments"] < 40:
        score += 25
    elif row["Assignments"] < 60:
        score += 15
    elif row["Assignments"] < 75:
        score += 10

    return min(score, 100)


def refresh_student_data(df):
    df = df.copy()

    for col in ["Attendance", "Marks", "Assignments", "Semester"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=[
        "Student ID", "Student", "Attendance",
        "Marks", "Assignments", "Semester"
    ])

    for col in ["Attendance", "Marks", "Assignments"]:
        df[col] = df[col].clip(0, 100)

    df["Risk"] = df.apply(calculate_risk, axis=1)
    df["Risk Score"] = df.apply(calculate_risk_score, axis=1)

    return df


# =========================================================
# 4. LOAD DATA
# =========================================================

@st.cache_data
def load_students():
    if not DATA_PATH.exists():
        return None

    df = pd.read_csv(DATA_PATH)
    df.columns = df.columns.str.strip().str.lower()

    required_columns = [
        "student_id", "name", "department",
        "semester", "attendance", "marks", "assignments"
    ]

    missing = [c for c in required_columns if c not in df.columns]

    if missing:
        raise ValueError("Missing CSV columns: " + ", ".join(missing))

    df = df.rename(columns={
        "student_id": "Student ID",
        "name": "Student",
        "department": "Department",
        "semester": "Semester",
        "attendance": "Attendance",
        "marks": "Marks",
        "assignments": "Assignments"
    })

    return refresh_student_data(df)


try:
    loaded_students = load_students()
except Exception as e:
    st.error(f"Dataset loading error: {e}")
    st.stop()

if loaded_students is None:
    st.error("Dataset not found. Make sure data/students.csv exists.")
    st.stop()

if "student_data" not in st.session_state:
    st.session_state.student_data = loaded_students.copy()

students = refresh_student_data(st.session_state.student_data)

# =========================================================
# 5. DATA STORAGE HELPERS
# =========================================================

def save_student_data(df):
    df = refresh_student_data(df)

    st.session_state.student_data = df.copy()

    save_df = df.drop(columns=["Risk", "Risk Score"], errors="ignore")

    save_df = save_df.rename(columns={
        "Student ID": "student_id",
        "Student": "name",
        "Department": "department",
        "Semester": "semester",
        "Attendance": "attendance",
        "Marks": "marks",
        "Assignments": "assignments"
    })

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    save_df.to_csv(DATA_PATH, index=False)

    st.cache_data.clear()


def generate_student_id(df):
    existing_ids = df["Student ID"].astype(str).tolist()

    numbers = []

    for student_id in existing_ids:
        if student_id.startswith("4VM24CS"):
            suffix = student_id[-3:]
            if suffix.isdigit():
                numbers.append(int(suffix))

    next_number = max(numbers, default=100) + 1

    while True:
        new_id = f"4VM24CS{next_number:03d}"
        if new_id not in existing_ids:
            return new_id
        next_number += 1


# =========================================================
# 6. GLOBAL METRICS
# =========================================================

total_students = len(students)

low_count = (students["Risk"] == "Low").sum()
moderate_count = (students["Risk"] == "Moderate").sum()
high_count = (students["Risk"] == "High").sum()
critical_count = (students["Risk"] == "Critical").sum()

at_risk_count = high_count + critical_count

risk_percentage = at_risk_count / total_students * 100 if total_students else 0

average_attendance = students["Attendance"].mean()
average_marks = students["Marks"].mean()
average_assignments = students["Assignments"].mean()

# =========================================================
# 7. CLEAN SIDEBAR: THEME, 9 MODULES, LOGOUT
# =========================================================

MAIN_MODULES = [
    "Smart Dashboard", "Student Management", "Risk Prediction Center",
    "Explainable AI", "Early Warning Center", "Recovery Planner",
    "Recovery Success Tracker", "Advanced Analytics", "Reports"
]

st.sidebar.markdown("### Appearance")
st.sidebar.radio("Theme", ["Light", "Dark"], horizontal=True, key="app_theme", label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.markdown("### Dashboard Features")
module_icons = {
    "Smart Dashboard": "▦", "Student Management": "♙", "Risk Prediction Center": "◎",
    "Explainable AI": "◈", "Early Warning Center": "⚑", "Recovery Planner": "↗",
    "Recovery Success Tracker": "✓", "Advanced Analytics": "⌁", "Reports": "▤"
}
module_labels = [f"{module_icons[m]}  {m}" for m in MAIN_MODULES]
label_to_module = dict(zip(module_labels, MAIN_MODULES))
if "sidebar_page" not in st.session_state or st.session_state.sidebar_page not in MAIN_MODULES:
    st.session_state.sidebar_page = "Smart Dashboard"
selected_label = st.sidebar.radio(
    "Choose module", module_labels,
    index=MAIN_MODULES.index(st.session_state.sidebar_page),
    key="main_module_nav", label_visibility="collapsed"
)
selected_module = label_to_module[selected_label]
st.session_state.sidebar_page = selected_module
st.session_state.current_page = selected_module

st.sidebar.divider()
if st.sidebar.button("Logout", use_container_width=True):
    st.session_state._post_login_landing_set = False
    st.session_state.pop("sidebar_page", None)
    st.session_state.pop("main_module_nav", None)
    logout_user()
    st.rerun()

# Map the nine primary modules to the existing page handlers, preserving the app's logic.
page = selected_module
if page == "Smart Dashboard":
    page = "Dashboard"
elif page == "Recovery Planner":
    page = st.selectbox("Recovery workspace", [
        "Personalized Recovery Planner", "Recovery Plans", "AI Recovery Pathway"
    ], key="recovery_workspace")
elif page == "Advanced Analytics":
    page = st.selectbox("Analytics workspace", [
        "Risk Analytics", "Risk Forecasting", "What-If Simulator",
        "Student Risk Trend Analyzer", "Subject-Level Intelligence",
        "Student Clustering", "Anomaly Detection", "Faculty / Mentor Dashboard",
        "Intervention Effectiveness Analyzer"
    ], key="analytics_workspace")
elif page == "Reports":
    page = "Academic Report Generator"

available_pages = [
    "Dashboard", "Student Management", "Risk Prediction Center", "Explainable AI",
    "Early Warning Center", "Personalized Recovery Planner", "Recovery Plans",
    "AI Recovery Pathway", "Recovery Success Tracker", "Risk Analytics",
    "Risk Forecasting", "What-If Simulator", "Student Risk Trend Analyzer",
    "Subject-Level Intelligence", "Student Clustering", "Anomaly Detection",
    "Faculty / Mentor Dashboard", "Intervention Effectiveness Analyzer",
    "Academic Report Generator"
]


def apply_chart_theme(fig, height=400):
    fig.update_layout(
        template=chart_template,
        paper_bgcolor=bg_color,
        plot_bgcolor=card_color,
        font=dict(color=text_color),
        height=height,
        margin=dict(l=30, r=20, t=60, b=40)
    )
    return fig


# Defensive role/page access check before rendering any page route.
if page not in available_pages:
    st.error("This workspace is not available.")
    st.stop()


# =========================================================
# 8. SMART DASHBOARD
# =========================================================


# =========================================================
# 8. SMART DASHBOARD
# =========================================================

if page == "Dashboard":

    # ---------- LIGHT BLUE DASHBOARD HEADER ----------
    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #EAF4FF, #C8E1FA, #B5D4F2);
        padding: 30px;
        border-radius: 15px;
        margin-bottom: 25px;
        border: 1px solid #B7D2EE;
    ">
        <h1 style="
            color: #0B1F3A !important;
            margin: 0;
            font-size: 32px;
            font-weight: 800;
        ">
            🎓 Student Academic Intelligence
        </h1>

        <p style="
            color: #294766 !important;
            margin-top: 12px;
            font-size: 16px;
            font-weight: 500;
        ">
            Smart Student Monitoring | Academic Risk Prediction |
            Performance Intelligence
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        f"Welcome, **{current_username}** | Role: **{current_role}**"
    )

    # ---------- KPI CARDS ----------
    st.subheader("📊 Academic Overview")

    def dashboard_card(title, value, subtitle, color, icon):
        st.markdown(f"""
        <div style="
            background:{card_color};
            border:1px solid {border_color};
            border-left:5px solid {color};
            border-radius:12px;
            padding:20px;
            min-height:125px;
        ">
            <div style="font-size:25px;">{icon}</div>
            <div style="color:{secondary_text};font-size:14px;">
                {title}
            </div>
            <div style="
                color:{text_color};
                font-size:30px;
                font-weight:700;
                margin:5px 0;
            ">{value}</div>
            <div style="color:{secondary_text};font-size:12px;">
                {subtitle}
            </div>
        </div>
        """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        dashboard_card(
            "Total Students", total_students,
            "Registered students", "#2563EB", "👨‍🎓"
        )

    with col2:
        dashboard_card(
            "High / Critical Risk", at_risk_count,
            f"{risk_percentage:.1f}% of students",
            "#DC2626", "🚨"
        )

    with col3:
        dashboard_card(
            "Average Attendance", f"{average_attendance:.1f}%",
            "Overall attendance", "#0D9488", "📅"
        )

    with col4:
        dashboard_card(
            "Average Marks", f"{average_marks:.1f}%",
            "Academic performance", "#7C3AED", "📚"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------- PERFORMANCE INDICATORS ----------
    st.subheader("📈 Academic Performance Indicators")

    col1, col2, col3 = st.columns(3)

    indicators = [
        ("Attendance", average_attendance, "#2563EB"),
        ("Marks", average_marks, "#0D9488"),
        ("Assignments", average_assignments, "#7C3AED")
    ]

    for col, (name, value, color) in zip(
        [col1, col2, col3], indicators
    ):
        with col:
            st.markdown(f"**{name}**")
            st.progress(float(np.clip(value / 100, 0, 1)))
            st.markdown(
                f"<h3 style='color:{color};'>{value:.1f}%</h3>",
                unsafe_allow_html=True
            )

    st.divider()

    # ---------- RISK INTELLIGENCE ----------
    st.subheader("🚨 Student Risk Intelligence")

    risk_data = pd.DataFrame({
        "Risk Level": risk_order,
        "Students": [
            low_count, moderate_count,
            high_count, critical_count
        ]
    })

    # Light chart theme for both Light and Dark app themes
    def apply_light_risk_chart_theme(fig, height=380):
        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="#F7FAFF",
            plot_bgcolor="#EEF4FB",
            font=dict(color="#0B1F3A", size=13),
            title_font=dict(color="#0B1F3A", size=18),
            height=height,
            margin=dict(l=30, r=20, t=65, b=40),
            legend=dict(font=dict(color="#0B1F3A"))
        )

        fig.update_xaxes(
            title_font=dict(color="#0B1F3A"),
            tickfont=dict(color="#334155"),
            gridcolor="#DCE6F1"
        )

        fig.update_yaxes(
            title_font=dict(color="#0B1F3A"),
            tickfont=dict(color="#334155"),
            gridcolor="#DCE6F1"
        )

        return fig

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Risk Distribution**")

        fig = px.pie(
            risk_data,
            names="Risk Level",
            values="Students",
            hole=0.60,
            color="Risk Level",
            color_discrete_map=risk_colors,
            title="Student Risk Distribution"
        )

        fig.update_traces(
            textinfo="percent+label",
            textposition="outside"
        )

        fig.add_annotation(
            text=f"<b>{total_students}</b><br>Students",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=19, color="#0B1F3A")
        )

        apply_light_risk_chart_theme(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**Students by Risk Category**")

        fig = px.bar(
            risk_data,
            x="Risk Level",
            y="Students",
            color="Risk Level",
            text="Students",
            color_discrete_map=risk_colors,
            title="Students by Risk Category"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(color="#0B1F3A")
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="Number of Students",
            xaxis_title="Risk Category"
        )

        apply_light_risk_chart_theme(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    # ---------- RISK SUMMARY ----------
    st.markdown("**Risk Category Summary**")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        dashboard_card(
            "Low Risk", low_count,
            "Good academic condition", "#0D9488", "🟢"
        )

    with col2:
        dashboard_card(
            "Moderate Risk", moderate_count,
            "Needs regular monitoring", "#D97706", "🟡"
        )

    with col3:
        dashboard_card(
            "High Risk", high_count,
            "Needs academic support", "#F97316", "🟠"
        )

    with col4:
        dashboard_card(
            "Critical Risk", critical_count,
            "Requires urgent attention", "#DC2626", "🔴"
        )

    if critical_count > 0:
        st.error(
            f"🚨 Immediate attention required for "
            f"{critical_count} critical-risk students."
        )
    elif high_count > 0:
        st.warning(
            f"⚠️ {high_count} high-risk students need monitoring."
        )
    else:
        st.success("No high or critical risk students detected.")

    st.divider()

    # ---------- PRIORITY STUDENTS ----------
    st.subheader("🚨 Students Requiring Immediate Attention")

    priority_students = students[
        students["Risk"].isin(["High", "Critical"])
    ].sort_values(
        "Risk Score",
        ascending=False
    )

    if not priority_students.empty:

        st.caption(
            "Students are ordered by their calculated risk score."
        )

        st.dataframe(
            priority_students[[
                "Student ID",
                "Student",
                "Department",
                "Risk",
                "Risk Score"
            ]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No priority students currently detected.")

    st.divider()

    # ---------- TOP PERFORMERS ----------
    st.subheader("🏆 Top 5 Academic Performers")

    top_students = students.sort_values(
        ["Marks", "Attendance"],
        ascending=False
    ).head(5)

    st.dataframe(
        top_students[[
            "Student ID",
            "Student",
            "Attendance",
            "Marks",
            "Assignments",
            "Risk"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.success(
        "Student Academic Intelligence Dashboard loaded successfully."
    )

    # ---------- KPI CARDS ----------
    st.subheader("📊 Academic Overview")

    def dashboard_card(title, value, subtitle, color, icon):
        st.markdown(f"""
        <div style="
            background:{card_color};
            border:1px solid {border_color};
            border-left:5px solid {color};
            border-radius:12px;
            padding:20px;
            min-height:125px;
        ">
            <div style="font-size:25px;">{icon}</div>
            <div style="color:{secondary_text};font-size:14px;">
                {title}
            </div>
            <div style="
                color:{text_color};
                font-size:30px;
                font-weight:700;
                margin:5px 0;
            ">{value}</div>
            <div style="color:{secondary_text};font-size:12px;">
                {subtitle}
            </div>
        </div>
        """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        dashboard_card(
            "Total Students", total_students,
            "Registered students", "#2563EB", "👨‍🎓"
        )

    with col2:
        dashboard_card(
            "High / Critical Risk", at_risk_count,
            f"{risk_percentage:.1f}% of students",
            "#DC2626", "🚨"
        )

    with col3:
        dashboard_card(
            "Average Attendance", f"{average_attendance:.1f}%",
            "Overall attendance", "#0D9488", "📅"
        )

    with col4:
        dashboard_card(
            "Average Marks", f"{average_marks:.1f}%",
            "Academic performance", "#7C3AED", "📚"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------- PERFORMANCE INDICATORS ----------
    st.subheader("📈 Academic Performance Indicators")

    col1, col2, col3 = st.columns(3)

    indicators = [
        ("Attendance", average_attendance, "#2563EB"),
        ("Marks", average_marks, "#0D9488"),
        ("Assignments", average_assignments, "#7C3AED")
    ]

    for col, (name, value, color) in zip(
        [col1, col2, col3], indicators
    ):
        with col:
            st.markdown(f"**{name}**")
            st.progress(float(np.clip(value / 100, 0, 1)))
            st.markdown(
                f"<h3 style='color:{color};'>{value:.1f}%</h3>",
                unsafe_allow_html=True
            )

    st.divider()

    # ---------- RISK INTELLIGENCE ----------
    st.subheader("🚨 Student Risk Intelligence")

    risk_data = pd.DataFrame({
        "Risk Level": risk_order,
        "Students": [
            low_count, moderate_count,
            high_count, critical_count
        ]
    })

    # Light chart theme for better visibility in both app themes
    def apply_light_risk_chart_theme(fig, height=380):
        fig.update_layout(
            template="plotly_white",
            paper_bgcolor="#F7FAFF",
            plot_bgcolor="#EEF4FB",
            font=dict(color="#0B1F3A", size=13),
            title_font=dict(color="#0B1F3A", size=18),
            height=height,
            margin=dict(l=30, r=20, t=65, b=40),
            legend=dict(
                font=dict(color="#0B1F3A")
            )
        )

        fig.update_xaxes(
            title_font=dict(color="#0B1F3A"),
            tickfont=dict(color="#334155"),
            gridcolor="#DCE6F1"
        )

        fig.update_yaxes(
            title_font=dict(color="#0B1F3A"),
            tickfont=dict(color="#334155"),
            gridcolor="#DCE6F1"
        )

        return fig

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Risk Distribution**")

        fig = px.pie(
            risk_data,
            names="Risk Level",
            values="Students",
            hole=0.60,
            color="Risk Level",
            color_discrete_map=risk_colors,
            title="Student Risk Distribution"
        )

        fig.update_traces(
            textinfo="percent+label",
            textposition="outside"
        )

        fig.add_annotation(
            text=f"<b>{total_students}</b><br>Students",
            x=0.5, y=0.5,
            showarrow=False,
            font=dict(size=19, color="#0B1F3A")
        )

        apply_light_risk_chart_theme(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**Students by Risk Category**")

        fig = px.bar(
            risk_data,
            x="Risk Level",
            y="Students",
            color="Risk Level",
            text="Students",
            color_discrete_map=risk_colors,
            title="Students by Risk Category"
        )

        fig.update_traces(
            textposition="outside",
            textfont=dict(color="#0B1F3A")
        )

        fig.update_layout(
            showlegend=False,
            yaxis_title="Number of Students",
            xaxis_title="Risk Category"
        )

        apply_light_risk_chart_theme(fig, 380)
        st.plotly_chart(fig, use_container_width=True)

    # ---------- RISK SUMMARY ----------
    st.markdown("**Risk Category Summary**")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        dashboard_card(
            "Low Risk", low_count,
            "Good academic condition", "#0D9488", "🟢"
        )

    with col2:
        dashboard_card(
            "Moderate Risk", moderate_count,
            "Needs regular monitoring", "#D97706", "🟡"
        )

    with col3:
        dashboard_card(
            "High Risk", high_count,
            "Needs academic support", "#F97316", "🟠"
        )

    with col4:
        dashboard_card(
            "Critical Risk", critical_count,
            "Requires urgent attention", "#DC2626", "🔴"
        )

    if critical_count > 0:
        st.error(
            f"🚨 Immediate attention required for "
            f"{critical_count} critical-risk students."
        )
    elif high_count > 0:
        st.warning(
            f"⚠️ {high_count} high-risk students need monitoring."
        )
    else:
        st.success("No high or critical risk students detected.")

    st.divider()

    # ---------- PRIORITY STUDENTS ----------
    st.subheader("🚨 Students Requiring Immediate Attention")

    priority_students = students[
        students["Risk"].isin(["High", "Critical"])
    ].sort_values(
        "Risk Score",
        ascending=False
    )

    if not priority_students.empty:

        st.caption(
            "Students are ordered by their calculated risk score."
        )

        st.dataframe(
            priority_students[[
                "Student ID",
                "Student",
                "Department",
                "Risk",
                "Risk Score"
            ]],
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No priority students currently detected.")

    st.divider()

    # ---------- TOP PERFORMERS ----------
    st.subheader("🏆 Top 5 Academic Performers")

    top_students = students.sort_values(
        ["Marks", "Attendance"],
        ascending=False
    ).head(5)

    st.dataframe(
        top_students[[
            "Student ID",
            "Student",
            "Attendance",
            "Marks",
            "Assignments",
            "Risk"
        ]],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.success(
        "Student Academic Intelligence Dashboard loaded successfully."
    )


# =========================================================
# 9. STUDENT MANAGEMENT SYSTEM
# =========================================================

elif page == "Student Management":

    st.title("👨‍🎓 Student Management System")
    st.caption("Register, update, search, manage, and explore student academic records.")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Student Records",
        "➕ Add Student",
        "✏️ Edit Student",
        "🗑️ Delete Student"
    ])

    # TAB 1: RECORDS, SEARCH & PROFILE
    with tab1:

        st.subheader("Student Records")

        col1, col2, col3 = st.columns(3)

        with col1:
            search = st.text_input("Search Name or USN", key="management_search")

        with col2:
            risk_filter = st.selectbox(
                "Risk Filter",
                ["All", "Low", "Moderate", "High", "Critical"],
                key="management_risk"
            )

        with col3:
            semester_filter = st.selectbox(
                "Semester",
                ["All"] + sorted(students["Semester"].dropna().unique().tolist()),
                key="management_semester"
            )

        filtered = students.copy()

        if search:
            filtered = filtered[
                filtered["Student"].str.contains(search, case=False, na=False)
                | filtered["Student ID"].str.contains(search, case=False, na=False)
            ]

        if risk_filter != "All":
            filtered = filtered[filtered["Risk"] == risk_filter]

        if semester_filter != "All":
            filtered = filtered[filtered["Semester"] == semester_filter]

        st.metric("Students Found", len(filtered))

        st.dataframe(
            filtered[[
                "Student ID", "Student", "Department", "Semester",
                "Attendance", "Marks", "Assignments", "Risk", "Risk Score"
            ]],
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("📄 Download Student Records")

        csv_data = filtered.drop(
            columns=["Risk Score"], errors="ignore"
        ).to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download CSV",
            csv_data,
            file_name="student_records.csv",
            mime="text/csv"
        )

        st.divider()
        st.subheader("🔎 Individual Student Profile")

        if not filtered.empty:

            chosen = st.selectbox(
                "Select Student",
                filtered["Student"].tolist(),
                key="profile_selection"
            )

            profile = filtered[filtered["Student"] == chosen].iloc[0]

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Attendance", f"{profile['Attendance']}%")
            col2.metric("Marks", f"{profile['Marks']}%")
            col3.metric("Assignments", f"{profile['Assignments']}%")
            col4.metric("Risk Score", profile["Risk Score"])

            st.markdown(f"### {profile['Student']}")
            st.write("**USN:**", profile["Student ID"])
            st.write("**Department:**", profile["Department"])
            st.write("**Semester:**", profile["Semester"])
            st.write("**Risk Level:**", profile["Risk"])

            profile_chart = pd.DataFrame({
                "Metric": ["Attendance", "Marks", "Assignments"],
                "Value": [
                    profile["Attendance"],
                    profile["Marks"],
                    profile["Assignments"]
                ]
            })

            fig = px.bar(
                profile_chart,
                x="Metric",
                y="Value",
                color="Metric",
                text_auto=".1f"
            )
            fig.update_layout(yaxis_range=[0, 100])
            apply_chart_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

        else:
            st.info("No students match the selected filters.")

    # TAB 2: ADD STUDENT
    with tab2:

        st.subheader("➕ Register New Student")

        new_id = generate_student_id(students)

        st.info(f"Automatically generated student USN: **{new_id}**")

        with st.form("add_student_form"):

            new_name = st.text_input("Student Name")
            new_department = st.selectbox("Department", ["CSE"])
            new_semester = st.selectbox("Semester", list(range(1, 9)), index=4)

            col1, col2, col3 = st.columns(3)

            with col1:
                new_attendance = st.number_input("Attendance (%)", 0.0, 100.0, 75.0)

            with col2:
                new_marks = st.number_input("Marks (%)", 0.0, 100.0, 60.0)

            with col3:
                new_assignments = st.number_input("Assignments (%)", 0.0, 100.0, 60.0)

            submitted = st.form_submit_button(
                "➕ Register Student",
                use_container_width=True
            )

            if submitted:

                if not new_name.strip():
                    st.error("Please enter the student's name.")

                elif new_id in students["Student ID"].values:
                    st.error("This USN already exists.")

                else:

                    new_record = pd.DataFrame([{
                        "Student ID": new_id,
                        "Student": new_name.strip(),
                        "Department": new_department,
                        "Semester": new_semester,
                        "Attendance": new_attendance,
                        "Marks": new_marks,
                        "Assignments": new_assignments
                    }])

                    updated = pd.concat([students, new_record], ignore_index=True)
                    save_student_data(updated)

                    st.success(f"Student {new_name} registered successfully!")
                    st.rerun()

    # TAB 3: EDIT STUDENT
    with tab3:

        st.subheader("✏️ Update Student Records")

        if not students.empty:

            edit_student_name = st.selectbox(
                "Select student to edit",
                students["Student"].tolist(),
                key="edit_student_select"
            )

            edit_record = students[
                students["Student"] == edit_student_name
            ].iloc[0]

            st.info(f"USN: {edit_record['Student ID']}")

            with st.form("edit_student_form"):

                edit_name = st.text_input(
                    "Student Name",
                    value=edit_record["Student"]
                )

                edit_department = st.selectbox(
                    "Department",
                    ["CSE"],
                    index=0
                )

                edit_semester = st.selectbox(
                    "Semester",
                    list(range(1, 9)),
                    index=int(edit_record["Semester"]) - 1
                )

                col1, col2, col3 = st.columns(3)

                with col1:
                    edit_attendance = st.number_input(
                        "Attendance (%)",
                        0.0,
                        100.0,
                        float(edit_record["Attendance"])
                    )

                with col2:
                    edit_marks = st.number_input(
                        "Marks (%)",
                        0.0,
                        100.0,
                        float(edit_record["Marks"])
                    )

                with col3:
                    edit_assignments = st.number_input(
                        "Assignments (%)",
                        0.0,
                        100.0,
                        float(edit_record["Assignments"])
                    )

                save_changes = st.form_submit_button(
                    "💾 Save Changes",
                    use_container_width=True
                )

                if save_changes:

                    if not edit_name.strip():
                        st.error("Student name cannot be empty.")

                    else:

                        updated = students.copy()
                        idx = updated.index[
                            updated["Student"] == edit_student_name
                        ][0]

                        updated.loc[idx, "Student"] = edit_name.strip()
                        updated.loc[idx, "Department"] = edit_department
                        updated.loc[idx, "Semester"] = edit_semester
                        updated.loc[idx, "Attendance"] = edit_attendance
                        updated.loc[idx, "Marks"] = edit_marks
                        updated.loc[idx, "Assignments"] = edit_assignments

                        save_student_data(updated)

                        st.success("Student records updated successfully!")
                        st.rerun()

    # TAB 4: DELETE STUDENT
    with tab4:

        st.subheader("🗑️ Remove Student Record")

        st.warning("Deleting a student will remove their record from the dataset.")

        if not students.empty:

            delete_student_name = st.selectbox(
                "Select student to delete",
                students["Student"].tolist(),
                key="delete_student_select"
            )

            delete_record = students[
                students["Student"] == delete_student_name
            ].iloc[0]

            st.write("**USN:**", delete_record["Student ID"])
            st.write("**Name:**", delete_record["Student"])
            st.write("**Risk Level:**", delete_record["Risk"])

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this student.",
                key="delete_confirmation"
            )

            if st.button("🗑️ Delete Student", disabled=not confirm_delete):

                updated = students[
                    students["Student"] != delete_student_name
                ].copy()

                save_student_data(updated)

                st.success(f"{delete_student_name} was deleted.")
                st.rerun()


# =========================================================
# 10. RISK PREDICTION CENTER
# =========================================================

elif page == "Risk Prediction Center":

    from risk_prediction import render_risk_prediction_page

    render_risk_prediction_page(
        students,
        apply_chart_theme,
        risk_colors
    )


# =========================================================
# 11. EXPLAINABLE AI
# =========================================================

elif page == "Explainable AI":

    from explainable_ai import render_explainable_ai

    render_explainable_ai(
        students,
        apply_chart_theme,
        risk_colors
    )


# =========================================================
# 12. RISK FORECASTING
# =========================================================

elif page == "Risk Forecasting":

    from risk_forecasting import render_risk_forecasting

    render_risk_forecasting(
        students,
        apply_chart_theme,
        risk_colors
    )


# =========================================================
# 13. ACADEMIC WHAT-IF SIMULATOR
# =========================================================

elif page == "What-If Simulator":

    from what_if_simulator import render_what_if_simulator

    render_what_if_simulator(
        students,
        apply_chart_theme,
        risk_colors
    )


# =========================================================
# 14. STUDENT RISK TREND ANALYZER
# =========================================================

elif page == "Student Risk Trend Analyzer":

    from student_risk_trend import render_student_risk_trend

    render_student_risk_trend(
        students,
        apply_chart_theme,
        risk_colors
    )


# =========================================================
# 15. SUBJECT-LEVEL INTELLIGENCE
# =========================================================

elif page == "Subject-Level Intelligence":

    from modules.subject_intelligence import render_subject_intelligence

    render_subject_intelligence(students)


# =========================================================
# 16. STUDENT CLUSTERING
# =========================================================

elif page == "Student Clustering":

    from modules.student_clustering import render_student_clustering

    render_student_clustering(students)


# =========================================================
# 16A. AI ANOMALY DETECTION
# =========================================================

elif page == "Anomaly Detection":

    render_anomaly_detection(students)


# =========================================================
# 16B. FACULTY / MENTOR DASHBOARD
# =========================================================

elif page == "Faculty / Mentor Dashboard":

    render_faculty_dashboard(students)


# =========================================================
# 16C. INTERVENTION EFFECTIVENESS ANALYZER
# =========================================================

elif page == "Intervention Effectiveness Analyzer":

    render_intervention_effectiveness(students)


# =========================================================
# 16D. ACADEMIC REPORT GENERATOR
# =========================================================

elif page == "Academic Report Generator":

    render_academic_report_generator(students)


# =========================================================
# 17. RISK ANALYTICS
# =========================================================

elif page == "Risk Analytics":

    st.title("📊 Academic Risk Analytics")
    st.caption("Explore academic indicators and risk patterns.")

    col1, col2, col3 = st.columns(3)

    col1.metric("Average Attendance", f"{average_attendance:.1f}%")
    col2.metric("Average Marks", f"{average_marks:.1f}%")
    col3.metric("Average Assignments", f"{average_assignments:.1f}%")

    st.divider()
    st.subheader("Risk Score Distribution")

    fig = px.histogram(
        students,
        x="Risk Score",
        color="Risk",
        nbins=10,
        color_discrete_map=risk_colors
    )
    apply_chart_theme(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Academic Performance Distribution")

    performance_data = students[
        ["Student", "Attendance", "Marks", "Assignments"]
    ].melt(
        id_vars="Student",
        var_name="Metric",
        value_name="Value"
    )

    fig = px.box(
        performance_data,
        x="Metric",
        y="Value",
        color="Metric"
    )
    apply_chart_theme(fig)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Risk-Level Academic Comparison")

    risk_analysis = students.groupby("Risk")[
        ["Attendance", "Marks", "Assignments"]
    ].mean().reindex(risk_order)

    st.dataframe(risk_analysis.round(2), use_container_width=True)


# =========================================================
# 17. SMART EARLY WARNING CENTER
# =========================================================

elif page == "Early Warning Center":

    render_early_warning(students)

elif page == "Personalized Recovery Planner":

    render_recovery_planner(students)
elif page == "Recovery Success Tracker":
    render_recovery_success_tracker(students)


# =========================================================
# 18. RECOVERY PLANS
# =========================================================

elif page == "Recovery Plans":

    st.title("🛠️ Student Recovery Plans")
    st.caption("Personalized academic support and mentor follow-up.")

    recovery_students = students[
        students["Risk"].isin(["High", "Critical", "Moderate"])
    ].sort_values("Risk Score", ascending=False)

    if recovery_students.empty:

        st.success("No students currently require recovery plans.")

    else:

        selected_student = st.selectbox(
            "Select Student",
            recovery_students["Student"].tolist()
        )

        student = recovery_students[
            recovery_students["Student"] == selected_student
        ].iloc[0]

        st.divider()
        st.subheader("Student Overview")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Attendance", f"{student['Attendance']}%")
        col2.metric("Marks", f"{student['Marks']}%")
        col3.metric("Assignments", f"{student['Assignments']}%")
        col4.metric("Risk Level", student["Risk"])

        st.subheader("🎯 Recommended Actions")

        if student["Attendance"] < 75:
            st.warning("Attendance Improvement Plan")
            st.write("- Attend upcoming classes regularly.")
            st.write("- Meet the mentor weekly.")
            st.write("- Review attendance every week.")

        if student["Marks"] < 75:
            st.warning("Academic Improvement Plan")
            st.write("- Create a subject-wise study timetable.")
            st.write("- Attend remedial sessions.")
            st.write("- Practice previous examination questions.")

        if student["Assignments"] < 75:
            st.warning("Assignment Improvement Plan")
            st.write("- Complete pending assignments.")
            st.write("- Submit work on time.")
            st.write("- Review faculty feedback.")

        st.divider()
        st.subheader("✅ Mentor Follow-up Checklist")

        st.checkbox("Student contacted")
        st.checkbox("Mentor meeting completed")
        st.checkbox("Study plan created")
        st.checkbox("Attendance reviewed")
        st.checkbox("Academic progress reviewed")
        st.checkbox("Follow-up scheduled")

        st.info("Recommended actions should be reviewed by faculty or mentors.")


# =========================================================
# 18A. AI RECOVERY PATHWAY
# =========================================================

elif page == "AI Recovery Pathway":

    render_recovery_pathway(students)


# =========================================================
# 19. DATABASE MANAGEMENT
# =========================================================

elif page == "Database Management":

    render_database_dashboard(students)


# =========================================================
# 20. ABOUT PROJECT
# =========================================================

elif page == "About Project":

    st.title("🎓 About Student Risk Prediction")

    st.markdown("""
    ## AI-Powered Student Risk Prediction & Academic Intelligence Platform

    An academic monitoring platform designed to identify students
    who may require additional academic support.

    ### Current Features

    - Smart academic dashboard
    - Student management and registration
    - Student profiles
    - Student record editing and deletion
    - Risk classification and scoring
    - Machine learning risk prediction
    - Explainable AI risk analysis
    - Risk forecasting simulation
    - Academic What-If Simulator
    - Student Risk Trend Analyzer
    - Subject-Level Intelligence
    - Student Clustering (K-Means)
    - AI Anomaly Detection (Isolation Forest)
    - AI Recovery Pathway
    - Faculty / Mentor Dashboard
    - Intervention Effectiveness Analyzer
    - Academic Report Generator
    - Risk analytics
    - Attendance, marks and assignment monitoring
    - Smart Early Warning Engine
    - Recovery plans
    - CSV data export
    - Solid navy-blue interface theme

    ### Academic Indicators

    - Attendance percentage
    - Academic marks
    - Assignment performance

    ### Risk Categories

    🟢 Low Risk
    🟡 Moderate Risk
    🟠 High Risk
    🔴 Critical Risk

    ### Technology Stack

    - Python
    - Streamlit
    - Pandas
    - NumPy
    - Plotly
    - Scikit-learn

    ### Advanced AI Features

    - Faculty / Mentor Dashboard
    - Machine learning risk prediction
    - Explainable AI
    - Risk forecasting
    - Academic What-If Simulator
    - Student Risk Trend Analyzer
    - Subject-Level Intelligence
    - Student clustering
    - AI anomaly detection
    - AI recovery pathway
    - Intervention effectiveness analysis
    - Academic report generation
    - SQLite database management and intervention storage
    - Database integration
    - Role-based login
    - Automated reports
    - Personalized recovery pathways
    """)

    st.divider()

    st.info(
        "The current risk classification is rule-based. "
        "The machine learning module is trained using synthetic academic data "
        "and is intended for demonstration and experimentation."
    )


# =========================================================
# 21. FOOTER
# =========================================================

st.sidebar.divider()
st.sidebar.caption("Student Risk Prediction")
st.sidebar.caption("Academic Intelligence Platform")
