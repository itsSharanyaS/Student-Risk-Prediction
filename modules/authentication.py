
import streamlit as st
import hmac


# =====================================================
# USER AUTHENTICATION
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
# PROFESSIONAL LOGIN PAGE
# =====================================================

def render_login():

    st.markdown("""
    <style>

    /* HIDE DEFAULT STREAMLIT ELEMENTS */

    #MainMenu,
    footer,
    header {
        visibility: hidden;
    }

    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 80% 10%, #16477d 0%, transparent 35%),
            linear-gradient(125deg, #061b3b 0%, #092d59 55%, #0b3970 100%);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1120px;
        padding-top: 4rem;
        padding-bottom: 2rem;
    }


    /* LEFT BRANDING PANEL */

    .brand-panel {
        color: white;
        padding: 30px 12px 15px 12px;
        text-align: center;
    }

    .cap-icon {
        font-size: 75px;
        line-height: 1.2;
        margin-bottom: 18px;
    }

    .brand-title {
        color: #ffffff;
        font-size: 35px;
        font-weight: 750;
        line-height: 1.15;
        letter-spacing: -1px;
        margin-bottom: 12px;
    }

    .brand-subtitle {
        color: #e2ecfa;
        font-size: 15px;
        margin-bottom: 24px;
    }

    .gold-line {
        width: 65px;
        height: 2px;
        background: #e9bd62;
        margin: 0 auto 24px auto;
    }

    .brand-tagline {
        color: #d5e4fa;
        font-size: 14px;
        font-style: italic;
        letter-spacing: 0.5px;
        margin-bottom: 48px;
    }

    .feature-row {
        display: flex;
        justify-content: center;
        align-items: stretch;
        margin-top: 10px;
    }

    .feature {
        width: 33.33%;
        color: #edf5ff;
        font-size: 12px;
        line-height: 1.5;
        padding: 8px 5px;
        border-right: 1px solid rgba(255,255,255,0.25);
    }

    .feature:last-child {
        border-right: none;
    }

    .feature-icon {
        font-size: 24px;
        display: block;
        margin-bottom: 5px;
    }


    /* WHITE LOGIN CARD */

    .st-key-login_card {
        background: #ffffff;
        border-radius: 19px;
        padding: 28px 28px 24px 28px;
        box-shadow: 0 18px 50px rgba(0,0,0,0.25);
        min-height: 475px;
    }

    .login-heading {
        color: #092650;
        font-size: 27px;
        font-weight: 750;
        text-align: center;
        margin-top: 2px;
        margin-bottom: 5px;
    }

    .login-subheading {
        color: #60718a;
        text-align: center;
        font-size: 12px;
        margin-bottom: 24px;
    }


    /* INPUT FIELDS */

    .st-key-login_card label {
        color: #243c5c !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }

    .st-key-login_card input {
        background: #fbfcff !important;
        border: 1px solid #dce4ef !important;
        border-radius: 9px !important;
        color: #18345b !important;
        min-height: 43px;
    }

    .st-key-login_card input:focus {
        border-color: #245b9d !important;
        box-shadow: 0 0 0 1px #245b9d !important;
    }


    /* CHECKBOX */

    .st-key-login_card [data-testid="stCheckbox"] label {
        color: #40536d !important;
        font-size: 12px !important;
    }


    /* LOGIN BUTTON */

    .st-key-login_card button[kind="primary"] {
        background: linear-gradient(90deg, #092c58, #164b83) !important;
        color: white !important;
        border: none !important;
        border-radius: 9px !important;
        height: 44px;
        font-weight: 650;
        width: 100%;
        transition: 0.2s ease;
    }

    .st-key-login_card button[kind="primary"]:hover {
        background: linear-gradient(90deg, #164b83, #2365a5) !important;
        box-shadow: 0 5px 15px rgba(9,44,88,0.2);
    }


    /* FORGOT PASSWORD */

    .forgot-password {
        text-align: right;
        color: #17549a;
        font-size: 11px;
        padding-top: 7px;
    }


    /* BOTTOM CONTENT */

    .secure-text {
        color: #63748b;
        font-size: 11px;
        text-align: center;
        margin-top: 17px;
    }

    .skyline {
        text-align: center;
        color: #d9e7f8;
        opacity: 0.8;
        font-size: 25px;
        margin-top: 20px;
        letter-spacing: 5px;
    }

    .login-footer {
        text-align: center;
        color: #8a9bb0;
        font-size: 10px;
        margin-top: 10px;
    }


    /* REMOVE FORM BORDER */

    .st-key-login_card .stForm {
        border: none;
    }


    /* MOBILE RESPONSIVENESS */

    @media (max-width: 750px) {

        .block-container {
            padding-top: 1rem;
        }

        .brand-title {
            font-size: 27px;
        }

        .brand-tagline {
            margin-bottom: 20px;
        }
    }

    </style>
    """, unsafe_allow_html=True)


    # =================================================
    # TWO-COLUMN LOGIN LAYOUT
    # =================================================

    left, right = st.columns([1.08, 0.92], gap="large")


    # =================================================
    # LEFT SIDE - PROJECT BRANDING
    # =================================================

    with left:

        st.markdown("""
        <div class="brand-panel">

            <div class="cap-icon">🎓</div>

            <div class="brand-title">
                Student Risk<br>
                Prediction System
            </div>

            <div class="brand-subtitle">
                AI-Powered Academic Intelligence Platform
            </div>

            <div class="gold-line"></div>

            <div class="brand-tagline">
                Predict&nbsp; • &nbsp;Prevent&nbsp; • &nbsp;Support
            </div>

            <div class="feature-row">

                <div class="feature">
                    <span class="feature-icon">📈</span>
                    Risk<br>Prediction
                </div>

                <div class="feature">
                    <span class="feature-icon">🛡️</span>
                    Early<br>Warning
                </div>

                <div class="feature">
                    <span class="feature-icon">📊</span>
                    Academic<br>Analytics
                </div>

            </div>

        </div>
        """, unsafe_allow_html=True)


    # =================================================
    # RIGHT SIDE - LOGIN FORM
    # =================================================

    with right:

        with st.container(key="login_card"):

            st.markdown("""
            <div class="login-heading">
                Welcome Back!
            </div>

            <div class="login-subheading">
                Sign in to continue your academic journey
            </div>
            """, unsafe_allow_html=True)


            # LOGIN FORM

            with st.form("login_form", clear_on_submit=False):

                username = st.text_input(
                    "Username",
                    placeholder="Enter your username"
                )

                password = st.text_input(
                    "Password",
                    placeholder="Enter your password",
                    type="password"
                )


                # REMEMBER ME AND FORGOT PASSWORD

                remember_col, forgot_col = st.columns([1, 1])

                with remember_col:

                    remember = st.checkbox("Remember Me")

                with forgot_col:

                    st.markdown("""
                    <div class="forgot-password">
                        Forgot Password?
                    </div>
                    """, unsafe_allow_html=True)


                # LOGIN BUTTON

                submitted = st.form_submit_button(
                    "➜  Login",
                    use_container_width=True,
                    type="primary"
                )


                # LOGIN VALIDATION

                if submitted:

                    username = username.strip().lower()

                    if not username or not password:

                        st.error(
                            "Please enter both username and password."
                        )

                    elif username in USERS and hmac.compare_digest(
                        password,
                        USERS[username]["password"]
                    ):

                        st.session_state.authenticated = True

                        st.session_state.username = username

                        st.session_state.user_role = USERS[username]["role"]

                        st.session_state.remember_me = remember

                        st.success("Login successful!")

                        st.rerun()

                    else:

                        st.error("Invalid username or password.")


            # BOTTOM LOGIN CARD CONTENT

            st.markdown("""
            <div class="secure-text">
                ───────── &nbsp; Secure • Trusted • Smart &nbsp; ─────────
            </div>

            <div class="skyline">
                ♜ &nbsp; ▥ &nbsp; ♜ &nbsp; ▤ &nbsp; ♜
            </div>

            <div class="login-footer">
                Student Risk Prediction System
            </div>
            """, unsafe_allow_html=True)


# =====================================================
# AUTHENTICATION HELPER FUNCTIONS
# =====================================================

def is_authenticated():

    return st.session_state.get("authenticated", False)


def get_user_role():

    return st.session_state.get("user_role", None)


def get_username():

    return st.session_state.get("username", None)


# =====================================================
# LOGOUT FUNCTION
# =====================================================

def logout_user():

    keys_to_clear = [
        "authenticated",
        "username",
        "user_role",
        "remember_me",
        "_post_login_landing_set",
        "current_page",
        "sidebar_page",
        "nav_select"
    ]

    for key in keys_to_clear:

        st.session_state.pop(key, None)

    st.rerun()
