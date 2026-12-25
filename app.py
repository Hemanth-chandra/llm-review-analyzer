import pandas as pd
import streamlit as st
import service

MAX_QUESTIONS = 20                  # per browser session, protects the free Groq quota
EXAMPLES = ["Which 3 artists earned the most revenue?",
            "How many tracks are longer than 5 minutes?",
            "Who is our best customer?"]

st.set_page_config(page_title="Text-to-SQL agent", page_icon="🎵")
st.title("Ask the music store database")
st.caption("English question → SQL → answer. Chinook SQLite database, read-only. "
           "LangGraph agent with self-correction, running on Groq.")

if "count" not in st.session_state:
    st.session_state.count = 0


@st.cache_data(ttl=3600, show_spinner=False)
def cached_answer(question):
    """Same question again within an hour = no new LLM calls."""
    return service.answer_question(question)


st.write("Try one:")
for col, example in zip(st.columns(len(EXAMPLES)), EXAMPLES):
    if col.button(example, width="stretch"):
        st.session_state.q = example          # fill the box, then ask
        st.session_state.ask_now = True

question = st.text_input("Your question", key="q",
                         placeholder="e.g. Which country spends the most?")
clicked = st.button("Ask", type="primary")

if (clicked or st.session_state.pop("ask_now", False)) and question.strip():
    if st.session_state.count >= MAX_QUESTIONS:
        st.warning(f"Demo limit reached ({MAX_QUESTIONS} questions per session).")
    else:
        st.session_state.count += 1
        with st.spinner("Writing and checking SQL..."):
            r = cached_answer(question.strip())
        st.success(r["answer"])
        if r["rows"]:
            st.dataframe(pd.DataFrame(r["rows"], columns=r["columns"]), hide_index=True)
        with st.expander("Show SQL"):
            st.code(r["sql"], language="sql", wrap_lines=True)
            st.caption(f"tries: {r['tries']} · tokens: {r['tokens']} · "
                       f"questions this session: {st.session_state.count}/{MAX_QUESTIONS}")