
import streamlit as st
import hashlib
import hmac


# =========================================================
# AUTHENTICATION CONFIGURATION
# =========================================================

USERS = {
    "admin": {
        "password": "Admin@123",
        "role": "Admin"
    },
    "faculty": {
        "password": "Faculty@123",
        "role": "Faculty"
    },
    "mentor": {
        "password": "Mentor@123",
        "role": "Mentor"
    }
}


# =========================================================
# PASSWORD HASHING
# =========================================================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# =========================================================
# LOGIN FUNCTION
# =========================================================

def login_user(username, password):

    if username not in USERS:
        return False

    stored_password = USERS[username]["password"]

    return hmac.compare_digest(password, stored_password)


# =========================================================
# PROFESSIONAL LOGIN PAGE
# =========================================================

def render_login():

        st.warning("NEW PROFESSIONAL LOGIN PAGE LOADED")

    # Custom CSS
    st.markdown("""
    <style>

    /* Main page */
    .stApp {
        background-color: #F4F7FC;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1150px;
        padding-top: 3rem;
        padding-bottom: 2rem;
    }

    /* Left information panel */
    .login-left {
        background: linear-gradient(145deg, #102A56, #174A87);
        padding: 55px 35px;
        border-radius: 18px;
        min-height: 490px;
        color: white;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }

    .login-left h1 {
        color: white;
        font-size: 34px;
        font-weight: 750;
        line-height: 1.3;
        margin-bottom: 15px;
    }

    .login-left p {
        color: #DCE8F8;
        font-size: 15px;
        line-height: 1.7;
    }

    .feature-item {
        color: white;
        font-size: 15px;
        margin-top: 22px;
        line-height: 1.5;
    }

    .feature-icon {
        color: #8FC5FF;
        font-size: 20px;
        margin-right: 10px;
    }

    /* Right panel heading */
    .login-heading {
        text-align: center;
        padding-top: 15px;
        padding-bottom: 15px;
    }

    .login-heading h2 {
        color: #17345F;
        font-size: 29px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .login-heading p {
        color: #718096;
        font-size: 14px;
    }

    /* Input fields */
    .stTextInput label {
        color: #263B59 !important;
        font-weight: 600 !important;
    }

    .stTextInput input {
        border-radius: 8px !important;
        border: 1px solid #D6DFEB !important;
        padding: 12px !important;
        background-color: #FFFFFF !important;
    }

    /* Login button */
    .stButton > button,
    [data-testid="stFormSubmitButton"] button {
        background-color: #1769AA !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        height: 45px !important;
        width: 100% !important;
        margin-top: 12px;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        background-color: #0F4F87 !important;
        color: white !important;
    }

    /* Footer */
    .login-footer {
        text-align: center;
        color: #8A96A8;
        font-size: 12px;
        margin-top: 25px;
    }

    </style>
    """, unsafe_allow_html=True)


    # Two-column layout
    left_col, right_col = st.columns(
        [1.1, 0.9],
        gap="large",
        vertical_alignment="center"
    )


    # =====================================================
    # LEFT SIDE - PROJECT INTRODUCTION
    # =====================================================

    with left_col:

        st.markdown("""
        <div class="login-left">

            <div style="font-size:42px; margin-bottom:20px;">
                🎓
            </div>

            <h1>
                Student Risk<br>
                Prediction System
            </h1>

            <p>
                Smarter Insights. Better Student Outcomes.
            </p>

            <p>
                An academic intelligence platform designed
                to identify students at academic risk,
                monitor performance and support early intervention.
            </p>

            <div class="feature-item">
                <span class="feature-icon">◈</span>
                <b>Predict Student Risk</b><br>
                Identify students who may need academic support.
            </div>

            <div class="feature-item">
                <span class="feature-icon">◈</span>
                <b>Track Performance</b><br>
                Monitor academic progress through data insights.
            </div>

            <div class="feature-item">
                <span class="feature-icon">◈</span>
                <b>Smart Recommendations</b><br>
                Support better academic decisions and interventions.
            </div>

        </div>
        """, unsafe_allow_html=True)


    # =====================================================
    # RIGHT SIDE - LOGIN FORM
    # =====================================================

    with right_col:

        st.markdown("""
        <div class="login-heading">

            <div style="font-size:38px;">🔐</div>

            <h2>Welcome Back!</h2>

            <p>Sign in to access your dashboard</p>

        </div>
        """, unsafe_allow_html=True)


        st.markdown("""
        <div style="
            background:#EAF2FC;
            color:#174A87;
            padding:12px;
            border-radius:8px;
            text-align:center;
            font-weight:600;
            margin-bottom:18px;">
            Admin / Faculty / Mentor Login
        </div>
        """, unsafe_allow_html=True)


        with st.form("professional_login_form"):

            username = st.text_input(
                "Username",
                placeholder="Enter your username",
                key="login_username"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )

            submitted = st.form_submit_button(
                "Sign In",
                use_container_width=True
            )


            if submitted:

                if login_user(username, password):

                    st.session_state.authenticated = True
                    st.session_state.username = username
                    st.session_state.user_role = USERS[username]["role"]

                    st.success("Login successful!")
                    st.rerun()

                else:

                    st.error("Invalid username or password")


        st.markdown("""
        <div class="login-footer">
            Student Risk Prediction System<br>
            Academic Intelligence & Early Warning Platform
        </div>
        """, unsafe_allow_html=True)


# =========================================================
# LOGOUT FUNCTION
# =========================================================

def logout_user():

    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.user_role = None

    st.rerun()


# =========================================================
# AUTHENTICATION STATUS
# =========================================================

def is_authenticated():

    return st.session_state.get("authenticated", False)


# =========================================================
# CURRENT USER ROLE
# =========================================================

def get_user_role():

    return st.session_state.get("user_role", None)


# =========================================================
# CURRENT USERNAME
# =========================================================

def get_username():

    return st.session_state.get("username", None)
