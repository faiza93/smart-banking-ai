import streamlit as st
from openai import OpenAI

# =============================
# 1. SET YOUR GROQ API KEY
# =============================
GROQ_API_KEY = "gsk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

# =============================
# 2. MULTI-USER DEMO DATABASE (SIMULATED BANKING DATA)
# =============================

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

# =============================
# 3. HELPER: DETECT USER NAME
# =============================

def detect_user_from_query(query: str):
    query = query.lower()
    for name in users.keys():
        if name in query:
            return name
    return None


# =============================
# 4. FUNCTION TO CALL GROQ LLM WITH DYNAMIC RAG
# =============================

def get_ai_response(user_question: str) -> str:

    # Initialize conversation memory
    if "pending_intent" not in st.session_state:
        st.session_state.pending_intent = None
    if "pending_user" not in st.session_state:
        st.session_state.pending_user = None

    detected_user = detect_user_from_query(user_question)

    # --- Step 1: If we were waiting for a name ---
    if st.session_state.pending_intent and detected_user:
        intent = st.session_state.pending_intent
        st.session_state.pending_intent = None

        user_info = users[detected_user]

        if intent == "balance":
            return f"Hello {detected_user.title()}, your current account balance is {user_info['balance']}."

        if intent == "transactions":
            return f"Here are the recent transactions for {detected_user.title()}:\n{user_info['transactions']}"

    # --- Step 2: Detect intent from question ---
    q = user_question.lower()

    if "balance" in q:
        st.session_state.pending_intent = "balance"
        return "Please provide the customer name to check the account balance."

    if "transaction" in q:
        st.session_state.pending_intent = "transactions"
        return "Please provide the customer name to retrieve recent transactions."

    # --- Step 3: FAQ / policy queries handled by LLM ---

    prompt = f"""
You are an AI-powered banking customer support agent.
Answer banking FAQs and policy questions accurately.

Bank Policies:
{bank_faq}

Customer Question:
{user_question}
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a secure professional banking assistant."},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content


# =============================
# 5. STREAMLIT UI (NATIONAL-LEVEL DESIGN, NO DROPDOWN)
# =============================

st.set_page_config(page_title="AI Banking Assistant", page_icon="🏦", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(120deg, #f8fafc, #e0f2fe, #eef2ff);
        color: #0f172a;
    }

    .hero-title {
        font-size: 56px;
        font-weight: 900;
        text-align: center;
        margin-bottom: 8px;
        background: linear-gradient(90deg, #2563eb, #06b6d4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-subtitle {
        text-align: center;
        font-size: 20px;
        color: #334155;
        margin-bottom: 25px;
    }

    .chat-container {
        background: rgba(255, 255, 255, 0.92);
        padding: 40px;
        border-radius: 28px;
        box-shadow: 0 30px 80px rgba(15, 23, 42, 0.12);
        border: 1px solid rgba(15, 23, 42, 0.05);
    }

    .footer {
        text-align: center;
        font-size: 14px;
        color: #64748b;
        margin-top: 30px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="hero-title">AI Banking Query Resolution Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Context-aware, multi-user, RAG-powered banking assistant</div>', unsafe_allow_html=True)

left, center, right = st.columns([1, 2, 1])

with center:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_input = st.chat_input("Ask about balance, transactions, loan eligibility, or bank policies…")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Retrieving secure banking data…"):
                ai_reply = get_ai_response(user_input)
                st.markdown(ai_reply)

        st.session_state.messages.append({"role": "assistant", "content": ai_reply})

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="footer">National Hackathon Demo • Intelligent Multi-User Banking AI</div>', unsafe_allow_html=True)


# =============================
# RUN
# =============================
# pip install streamlit openai
# streamlit run app.py

