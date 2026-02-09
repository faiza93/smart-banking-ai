import streamlit as st
from openai import OpenAI

# CONFIG: GROQ Api
GROQ_API_KEY = "gsk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

# DEMO MULTI‑USER DATABASE
users = {
    "faiza": {
        "balance": "₹52,340",
        "transactions": """
• 05 Feb – Amazon purchase – ₹1,299
• 04 Feb – Swiggy order – ₹420
• 01 Feb – Salary credited – ₹45,000
• 28 Jan – Electricity bill – ₹2,150
""",
    },
    "rahul": {
        "balance": "₹18,920",
        "transactions": """
• 06 Feb – Flipkart – ₹2,499
• 03 Feb – Petrol – ₹1,200
• 01 Feb – Salary credited – ₹30,000
""",
    },
    "ananya": {
        "balance": "₹74,110",
        "transactions": """
• 05 Feb – Zomato – ₹350
• 02 Feb – Uber – ₹540
• 01 Feb – Salary credited – ₹60,000
""",
    },
}

bank_faq = """
Savings account interest rate is 3% per year.
Minimum balance required is ₹10,000.
Customer care timing is 9 AM to 6 PM, Monday to Saturday.
Loan eligibility requires salary above ₹25,000, age between 21–60, and CIBIL score above 650.
Net banking and mobile banking are available 24/7.
"""


# SESSION STATE INIT
if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_intent" not in st.session_state:
    st.session_state.pending_intent = None


# HELPER FUNCTIONS

def detect_user(query: str):
    q = query.lower()
    for name in users:
        if name in q:
            return name
    return None


def get_ai_response(user_question: str) -> str:
    """Handles intent + FAQ via LLM."""

    detected_user = detect_user(user_question)

    # ===== Handle pending intent =====
    if st.session_state.pending_intent and detected_user:
        intent = st.session_state.pending_intent
        st.session_state.pending_intent = None
        user_info = users[detected_user]

        if intent == "balance":
            return f"💳 Hello {detected_user.title()}!\n\nYour current **account balance** is:\n\n### {user_info['balance']}"

        if intent == "transactions":
            return f"📄 Recent transactions for **{detected_user.title()}**:\n{user_info['transactions']}"

    # ===== Detect new intent =====
    q = user_question.lower()

    if "balance" in q:
        st.session_state.pending_intent = "balance"
        return "Please provide the **customer name** to check the balance."

    if "transaction" in q:
        st.session_state.pending_intent = "transactions"
        return "Please provide the **customer name** to fetch recent transactions."

    # ===== FAQ via LLM =====
    prompt = f"""
You are a professional banking assistant.
Answer clearly using the bank policy below.

Bank Policy:
{bank_faq}

Question:
{user_question}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a helpful banking assistant."},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content



# PAGE CONFIG
st.set_page_config(page_title="Smart Banking AI", page_icon="💳", layout="wide")


# PREMIUM UI STYLING
st.markdown(
    """
<style>
#MainMenu, footer, header {visibility: hidden;}

.stApp {
    background: linear-gradient(135deg, #020617, #0f172a 40%, #020617);
    color: #f1f5f9;
    font-family: 'Inter', sans-serif;
}

.hero {
    text-align: center;
    padding: 60px 20px 20px 20px;
}

.hero h1 {
    font-size: 64px;
    font-weight: 900;
    background: linear-gradient(90deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.hero p {
    font-size: 20px;
    color: #cbd5f5;
}

.chat-box {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.15);
    backdrop-filter: blur(20px);
    padding: 40px;
    border-radius: 24px;
    box-shadow: 0 30px 80px rgba(0,0,0,0.6);
}

/* White readable chat bubbles */
div[data-testid="stChatMessageContent"] {
    background: white !important;
    color: #020617 !important;
    border-radius: 14px !important;
    padding: 12px 16px !important;
    font-size: 16px !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# HERO HEADER
st.markdown(
    """
<div class="hero">
    <h1>Bankbot AI</h1>
    <p>Next‑Gen Conversational Banking • Secure • Real‑Time • Intelligent</p>
</div>
""",
    unsafe_allow_html=True,
)


# CHAT CONTAINER
left, center, right = st.columns([1, 2, 1])

with center:
    st.markdown('<div class="chat-box">', unsafe_allow_html=True)

    # Show previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # ===== Chat input =====
    user_input = st.chat_input("Ask anything about your banking…")

    if user_input:
        # Store user message
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Show assistant thinking UI immediately
        with st.chat_message("assistant"):
            with st.spinner("⚡ Generating secure AI response…"):
                ai_reply = get_ai_response(user_input)
                st.markdown(ai_reply)

        # Store AI reply
        st.session_state.messages.append({"role": "assistant", "content": ai_reply})

    st.markdown('</div>', unsafe_allow_html=True)


# FOOTER
st.markdown(
    """
<div style='text-align:center; margin-top:30px; color:#94a3b8;'>
     Secure • Intelligent • Future-Ready
</div>
""",
    unsafe_allow_html=True,
)



