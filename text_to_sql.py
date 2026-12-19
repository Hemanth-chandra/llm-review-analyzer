
import re
from llm import ask
from schema import get_schema, connect_readonly

SCHEMA = get_schema()


SQL_SYSTEM = f"""You are a Text-to-SQL assistant.
Convert the user's question into one SQLite SELECT query.

Use only the tables and columns in this database schema:

{SCHEMA}

Rules:
- Return only one SQL query.
- Use SQLite syntax.
- Only SELECT queries are allowed.
- Never use INSERT, UPDATE, DELETE, DROP, ALTER or CREATE.
- Do not invent table names or column names.
- If the question cannot be answered using this database, return exactly:
SELECT 'CANNOT_ANSWER';
"""


ANSWER_SYSTEM = """You turn SQL results into a short answer (1-2 sentences).
Use only the rows given. Never invent numbers.
Words like best, biggest, top, most popular, favourite are ALWAYS vague.
If the question uses one of them, your answer must start with
"Taking '<word>' as <the measure the SQL used>:", for example:
"Taking 'best' as highest total sales: Store A sold 120 units."
Never include emails, phone numbers or addresses unless the user asked for them.
"""


def extract_sql(text):
    m = re.search(r"```(?:sql)?\s*(.*?)```", text, re.S | re.I)
    return (m.group(1) if m else text).strip()


def is_safe(sql):
    s = sql.strip().rstrip(";").strip().lower()
    return s.startswith(("select", "with")) and ";" not in s


def run_sql(sql, max_rows=20):
    con = connect_readonly()
    try:
        cur = con.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchmany(max_rows)
        return cols, rows
    finally:
        con.close()


def text_to_sql(question):
    raw, t1 = ask(question, system=SQL_SYSTEM)

    sql = extract_sql(raw)

    if not is_safe(sql):
        return "Unsafe SQL query blocked.", t1

    if "CANNOT_ANSWER" in sql.upper():
        return "I cannot answer this question using the database.", t1

    try:
        cols, rows = run_sql(sql)
    except Exception as e:
        return f"SQL error: {e}", t1

    prompt = f"""Question: {question}

SQL used:
{sql}

SQL results:
Columns: {cols}
Rows: {rows}

Give a short answer using only these SQL results.
"""

    answer, t2 = ask(prompt, system=ANSWER_SYSTEM)

    return answer, t1 + t2


if __name__ == "__main__":
    while True:
        question = input("\nAsk a question (or 'exit'): ")

        if question.lower() == "exit":
            break

        answer, tokens = text_to_sql(question)

        print("\nAnswer:", answer)
        print("Tokens:", tokens)
