import streamlit as st
from src.auth import register_user, login_user, validate_token
from src.stripe_integration import create_checkout_session
from src.database import get_user_by_email

# Initialize session state for auth token
if 'token' not in st.session_state:
    st.session_state['token'] = None
if 'email' not in st.session_state:
    st.session_state['email'] = None

def render_login():
    st.title("Login")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

        if submit:
            res = login_user(email, password)
            if res.get("success"):
                st.session_state['token'] = res.get("token")
                st.session_state['email'] = email
                st.success("Logged in successfully! Navigate to Dashboard.")
                st.rerun()
            else:
                st.error(res.get("error"))

def render_register():
    st.title("Register")

    with st.form("register_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Register")

        if submit:
            res = register_user(email, password)
            if res.get("success"):
                st.success("Registered successfully! Please navigate to Login.")
            else:
                st.error(res.get("error"))

@st.cache_data(ttl=60)
def cached_get_user_by_email(email: str):
    return get_user_by_email(email)

def render_dashboard():
    st.title("Protected Dashboard")

    token = st.session_state.get('token')
    if not token:
        st.warning("Please login to access the dashboard.")
        return

    validation = validate_token(token)
    if not validation.get("valid"):
        st.error("Invalid or expired session. Please login again.")
        st.session_state['token'] = None
        st.session_state['email'] = None
        return

    email = validation.get("email")
    user = cached_get_user_by_email(email)

    if user:
        st.write(f"Welcome to your dashboard, {email}!")
        st.write(f"Current Subscription Tier: {user.get('subscription_tier')}")

        if st.button("Logout"):
            st.session_state['token'] = None
            st.session_state['email'] = None
            st.rerun()

def render_pricing():
    st.title("Pricing / Upgrade")

    token = st.session_state.get('token')
    if not token:
        st.warning("Please login to upgrade.")
        return

    validation = validate_token(token)
    if not validation.get("valid"):
        st.error("Invalid or expired session. Please login again.")
        return

    email = validation.get("email")
    user = cached_get_user_by_email(email)

    if user and user.get("subscription_tier") == "premium":
        st.success("You are already on the Premium plan!")
        return

    st.write("Upgrade to Premium for exclusive features!")

    if st.button("Upgrade Now ($9.99/mo)"):
        url = create_checkout_session(email, "premium")
        if url:
            st.markdown(f"[Click here to complete your purchase]({url})")
        else:
            st.error("Failed to create checkout session.")

pages = {
    "Login": render_login,
    "Register": render_register,
    "Dashboard": render_dashboard,
    "Pricing": render_pricing,
}

st.sidebar.title("Navigation")
selection = st.sidebar.radio("Go to", list(pages.keys()))

page = pages[selection]
page()
