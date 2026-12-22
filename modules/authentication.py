
import streamlit as st
import hashlib
import hmac


# =====================================================
# AUTHENTICATION CONFIGURATION
# =====================================================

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


# =====================================================
# PASSWORD HASHING
# =====================================================

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


# =====================================================
# LOGIN VALIDATION
# =====================================================

def login_user(username, password):

    if username not in USERS:
        return False

    stored_password = USERS[username]["password"]

    return hmac.compare_digest(password, stored_password)


# =====================================================
# PROFESSIONAL LOGIN PAGE
# =====================================================

def render_login():

    # ---------------- CSS DESIGN ----------------

    st.markdown("""
    <style>

    .stApp {
        background: #F3F6FB;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stMainBlockContainer"] {
        max-width: 1200px;
        padding-top: 3rem;
    }

    .login-left {
        background: linear-gradient(145deg, #102A56, #1D5796);
        padding: 45px 32px;
        border-radius: 18px;
        min-height: 520px;
        color: white;
    }

    .login-left h1 {
        color: white !important;
        font-size: 32px;
        font-weight: 750;
        line-height: 1.3;
    }

    .login-left p {
        color: #DCE8F8 !important;
        font-size: 14px;
        line-height: 1.7;
    }

    .feature-item {
        color: white;
        font-size: 14px;
        margin-top: 22px;
        line-height: 1.6;
    }

    .feature-icon {
        color: #91C9FF;
        font-size: 20px;
        margin-right: 8px;
    }

    .login-heading {
        text-align: center;
        padding: 20px 0;
    }

    .login-heading h2 {
        color: #17345F !important;
        font-size: 29px;
        font-weight: 700;
    }

    .login-heading p {
        color: #718096 !important;
        font-size: 14px;
    }

    .stTextInput label {
        color: #263B59 !important;
        font-weight: 600 !important;
    }

    .stTextInput input {
        border-radius: 8px !important;
        border: 1px solid #D6DFEB !important;
        background-color: white !important;
        color: #172B4D !important;
    }

    .stForm {
        background-color: white;
        padding: 22px;
        border-radius: 14px;
        border: 1px solid #E1E8F0;
    }

    .stFormSubmitButton button {
        background-color: #1769AA !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        height: 45px !important;
        font-weight: 600 !important;
    }

    .stFormSubmitButton button:hover {
        background-color: #0F4F87 !important;
    }

    .login-footer {
        text-align: center;
        color: #8995A5;
        font-size: 12px;
        margin-top: 25px;
    }

    </style>
    """, unsafe_allow_html=True)


    # ---------------- TWO COLUMN LAYOUT ----------------

    left_col, right_col = st.columns(
        [1.1, 0.9],
        gap="large",
        vertical_alignment="center"
    )


    # =================================================
    # LEFT PANEL
    # =================================================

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
                <b>Smarter Insights. Better Student Outcomes.</b>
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


    # =================================================
    # RIGHT PANEL
    # =================================================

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


        # ---------------- LOGIN FORM ----------------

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


        # ---------------- FOOTER ----------------

        st.markdown("""
        <div class="login-footer">
            Student Risk Prediction System<br>
            Academic Intelligence & Early Warning Platform
        </div>
        """, unsafe_allow_html=True)


# =====================================================
# LOGOUT FUNCTION
# =====================================================

def logout_user():

    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.user_role = None

    st.rerun()


# =====================================================
# AUTHENTICATION STATUS
# =====================================================

def is_authenticated():

    return st.session_state.get("authenticated", False)


# =====================================================
# CURRENT USER ROLE
# =====================================================

def get_user_role():

    return st.session_state.get("user_role", None)


# =====================================================
# CURRENT USERNAME
# =====================================================

def get_username():

    return st.session_state.get("username", None)
