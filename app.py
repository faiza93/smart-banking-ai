import streamlit as st
from openai import OpenAI

# =============================
# 1. SET YOUR OPENAI API KEY
# =============================
# Replace with your real API key
OPENAI_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

client = OpenAI(api_key=OPENAI_API_KEY)

# =============================
# 2. SIMPLE BANK KNOWLEDGE BASE (RAG DATA)
# =============================
bank_knowledge = """
Savings account interest rate is 3% per year.
Minimum balance required is ₹10,000.
Loan eligibility requires salary above ₹25,000 and age between 21 and 60.
Customer care timing is 9 AM to 6 PM, Monday to Saturday.
Recent transactions can be viewed in the mobile banking app.
"""

# =============================
# 3. FUNCTION TO CALL OPENAI API
# =============================

def get_ai_response(user_question):
    """Send question + bank data to OpenAI and return answer."""

    prompt = f"""
You are a helpful banking customer support assistant.
Answer ONLY using the bank information provided below.
If the answer is not available, politely say you don't have access.

Bank Information:
{bank_knowledge}

Customer Question:
{user_question}
"""

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        messages=[
            {"role": "system", "content": "You are a banking assistant."},
            {"role": "user", "content": prompt},
        ],
    )

    return response.choices[0].message.content


# =============================
# 4. STREAMLIT UI (CATCHY HACKATHON DESIGN)
# =============================

st.set_page_config(page_title="AI Banking Assistant", page_icon="🏦", layout="wide")

# -------- Advanced Modern CSS --------
st.markdown(
    """
    <style>

    /* Animated gradient background */
    .stApp {
        background: radial-gradient(circle at 20% 20%, #1e3a8a, transparent 40%),
                    radial-gradient(circle at 80% 80%, #0ea5e9, transparent 40%),
                    linear-gradient(135deg, #020617, #020617);
        color: white;
        animation: fadeIn 1.2s ease-in;
    }

    @keyframes fadeIn {
        from {opacity: 0; transform: translateY(10px);} 
        to {opacity: 1; transform: translateY(0);} 
    }

    /* Title styling */
    .title {
        font-size: 52px;
        font-weight: 900;
        text-align: center;
        letter-spacing: 1px;
        margin-bottom: 8px;
        background: linear-gradient(90deg, #38bdf8, #6366f1, #22c55e);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        color: #cbd5f5;
        margin-bottom: 30px;
    }

    /* Glass chat container */
    .chat-container {
        background: rgba(15, 23, 42, 0.55);
        backdrop-filter: blur(18px);
        -webkit-backdrop-filter: blur(18px);
        padding: 32px;
        border-radius: 26px;
        box-shadow: 0 25px 60px rgba(0,0,0,0.65);
        border: 1px solid rgba(255,255,255,0.08);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .chat-container:hover {
        transform: translateY(-4px);
        box-shadow: 0 35px 80px rgba(0,0,0,0.8);
    }

    /* Footer */
    .footer {
        text-align: center;
        font-size: 14px;
        color: #94a3b8;
        margin-top: 24px;
        opacity: 0.8;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# -------- Header --------
st.markdown('<div class="title">AI Banking Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Next-gen AI support for smarter digital banking</div>', unsafe_allow_html=True)

# -------- Centered Chat Layout --------
left, center, right = st.columns([1, 2, 1])

with center:
    st.markdown('<div class="chat-container">', unsafe_allow_html=True)

    # Chat history storage
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Display previous messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # User input box
    user_input = st.chat_input("Ask anything about your bank account, loans, or policies…")

    if user_input:
        # Show user message
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Get AI response
        with st.chat_message("assistant"):
            with st.spinner("AI is thinking…"):
                ai_reply = get_ai_response(user_input)
                st.markdown(ai_reply)

        # Save AI reply
        st.session_state.messages.append({"role": "assistant", "content": ai_reply})

    st.markdown('</div>', unsafe_allow_html=True)

# -------- Footer --------
st.markdown('<div class="footer">Built for AI Hackathon • Secure • Intelligent • Future-Ready</div>', unsafe_allow_html=True)


# =============================
# 5. HOW TO RUN (for you)
# =============================
# 1. Install requirements:
#    pip install streamlit openai
#
# 2. Add your OpenAI API key above.
#
# 3. Run in terminal:
#    streamlit run app.py
#
# =============================
# This is a BASIC RAG chatbot for hackathon demo.
# =============================
