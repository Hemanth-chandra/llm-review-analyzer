import pandas as pd
import streamlit as st
from llm import ask
from sql_agent import solve
from text_to_sql import ANSWER_SYSTEM, run_sql

DEMO_MODEL = "openai/gpt-oss-20b"   # Exp 15: same accuracy as 120B on Chinook, fewer tokens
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
def answer_question(question):
    """Same question again within an hour = no new LLM calls."""
    s = solve(question, model=DEMO_MODEL, max_tries=3)
    result = {"sql": s["sql"], "tries": s["tries"], "tokens": s["tokens"],
              "cols": [], "rows": [], "answer": ""}
    if "CANNOT_ANSWER" in s["sql"].upper():
        result["answer"] = "I can only answer questions about this music store database."
        return result
    if s["error"]:
        result["answer"] = f"Sorry, I could not build a working query. Last error: {s['error']}"
        return result
    cols, rows = run_sql(s["sql"])
    prompt = (f"Question: {question}\n\nSQL used:\n{s['sql']}\n\n"
              f"SQL results:\nColumns: {cols}\nRows: {rows}\n\n"
              "Give a short answer using only these SQL results.")
    text, t = ask(prompt, system=ANSWER_SYSTEM, model=DEMO_MODEL)
    result.update(cols=cols, rows=rows, answer=text, tokens=s["tokens"] + t)
    return result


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
            r = answer_question(question.strip())
        st.success(r["answer"])
        if r["rows"]:
            st.dataframe(pd.DataFrame(r["rows"], columns=r["cols"]), hide_index=True)
        with st.expander("Show SQL"):
            st.code(r["sql"], language="sql", wrap_lines=True)
            st.caption(f"tries: {r['tries']} · tokens: {r['tokens']} · "
                       f"questions this session: {st.session_state.count}/{MAX_QUESTIONS}")