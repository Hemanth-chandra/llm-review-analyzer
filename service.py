from llm import ask
from sql_agent import solve
from text_to_sql import ANSWER_SYSTEM, run_sql

DEMO_MODEL = "openai/gpt-oss-20b"   # Exp 15: same accuracy as 120B on Chinook, fewer tokens


def answer_question(question, model=DEMO_MODEL):
    """One brain for both faces: the Streamlit app and the API call this."""
    s = solve(question, model=model, max_tries=3)
    result = {"status": "ok", "answer": "", "sql": s["sql"], "columns": [], "rows": [],
              "tries": s["tries"], "tokens": s["tokens"]}
    if "CANNOT_ANSWER" in s["sql"].upper():
        result.update(status="refused",
                      answer="I can only answer questions about this music store database.")
        return result
    if s["error"]:
        result.update(status="failed",
                      answer=f"Sorry, I could not build a working query. Last error: {s['error']}")
        return result
    cols, rows = run_sql(s["sql"])
    prompt = (f"Question: {question}\n\nSQL used:\n{s['sql']}\n\n"
              f"SQL results:\nColumns: {cols}\nRows: {rows}\n\n"
              "Give a short answer using only these SQL results.")
    text, t = ask(prompt, system=ANSWER_SYSTEM, model=model)
    result.update(answer=text, columns=cols, rows=[list(r) for r in rows],
                  tokens=s["tokens"] + t)
    return result