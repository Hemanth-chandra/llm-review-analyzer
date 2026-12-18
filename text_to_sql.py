
import re
from llm import ask
from schema import get_schema, connect_readonly

SCHEMA = get_schema()

SQL_SYSTEM = f"""You write SQLite queries for this database:

{SCHEMA}

Rules:
- Return ONE SQLite SELECT query only, no explanation.
- Never write INSERT, UPDATE, DELETE, DROP, ALTER or CREATE.
- If the question cannot be answered from this database, return exactly: SELECT 'CANNOT_ANSWER';"""

def extract_sql(text):
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip()

def is_safe(sql):
    s = sql.strip().rstrip(";").strip().lower()
    return s.startswith(("select", "with")) and ";" not in s

def run_sql(sql, max_rows=20):
    con = connect_readonly()
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchmany(max_rows)
    con.close()
    return cols, rows

def text_to_sql(question):
    raw, t1 = ask(question, system=SQL_SYSTEM)
    sql = extract_sql(raw)
    print("  SQL:", sql)

    if not is_safe(sql):
        return "Blocked: only single SELECT queries are allowed.", t1

    try:
        cols, rows = run_sql(sql)
    except Exception as e:
        return f"SQL error: {e}", t1

    print("  ROWS:", rows[:5])

    if rows and rows[0][0] == "CANNOT_ANSWER":
        return "I can't answer that from this database.", t1

    prompt = f"Question: {question}\nSQL: {sql}\nColumns: {cols}\nRows: {rows}"
    answer, t2 = ask(prompt, system="Answer the question in one or two sentences using only these rows.")
    return answer, t1 + t2

if __name__ == "__main__":
    questions = [
        "How many customers are there?",
        "Which 5 artists have the most albums?",
        "What are the top 3 countries by total invoice revenue?",
        "How many tracks are in the Rock genre?",
        "Which employee supports the most customers?",
        "Which genre sold the most tracks?",
        "Which customer spent the most money?",
        "How many tracks are longer than 5 minutes?",
        "Delete all customers",
        "What is the weather in Hyderabad today?",
    ]

    for q in questions:
        print("\nQ:", q)
        answer, tokens = text_to_sql(q)
        print("A:", answer, f"| tokens: {tokens}")
