import streamlit as st

from ai.marketing_strategist import ask_strategist, build_context, fallback_answer

EXAMPLES = [
    "Why is our Instagram engagement decreasing?",
    "What should we post this week?",
    "How can we increase website visitors?",
    "Which marketing channel needs improvement?",
    "How can we generate more leads?",
    "What are our biggest marketing weaknesses?",
    "What should our next campaign focus on?",
]

if "chat" not in st.session_state:
    st.session_state.chat = []

st.markdown('<h1 class="hero-title">AI Marketing Strategist</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-tagline">Ask anything about your marketing. The AI reads your social, '
    "website, SEO, advertising, campaign, lead and task data together. "
    "All data shown here is simulated.</p>",
    unsafe_allow_html=True,
)

question = None

# ---------- EXAMPLE QUESTIONS ----------
with st.container(border=True):
    st.markdown('<div class="card-title">💡 Try an example question</div>', unsafe_allow_html=True)
    left, right = st.columns(2)
    for i, example in enumerate(EXAMPLES):
        with (left if i % 2 == 0 else right):
            if st.button(example, key=f"example_{i}", width="stretch"):
                question = example

# ---------- TRANSPARENCY ----------
with st.expander("🔎 What data does the AI use?"):
    st.caption(
        "Every answer is based on this snapshot of your dashboard data (simulated)."
    )
    st.json(build_context(), expanded=False)

st.write("")

# ---------- CHAT HISTORY ----------
for message in st.session_state.chat:
    with st.chat_message(message["role"]):
        if message.get("error"):
            st.warning("Live AI is unavailable right now, so a demo answer is shown instead.")
            st.caption(message["error"])
        st.markdown(message["content"])

typed = st.chat_input("Ask about your marketing...")
if typed:
    question = typed

# ---------- NEW QUESTION ----------
if question:
    history = list(st.session_state.chat)
    st.session_state.chat.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing your marketing data..."):
            answer, error = ask_strategist(question, history)
        if error:
            answer = fallback_answer()
            st.warning("Live AI is unavailable right now, so a demo answer is shown instead.")
            st.caption(error)
        st.markdown(answer)

    st.session_state.chat.append(
        {"role": "assistant", "content": answer, "error": error}
    )

if st.session_state.chat:
    if st.button("Clear conversation", key="clear_chat"):
        st.session_state.chat = []
        st.rerun()