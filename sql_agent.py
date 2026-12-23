import re
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from llm import ask, MODEL
from text_to_sql import SQL_SYSTEM, SCHEMA, extract_sql, is_safe
from schema import connect_readonly


class SQLState(TypedDict):
    question: str
    model: str
    max_tries: int
    hide_columns: bool
    sql: str
    rows: list
    error: str
    tries: int
    tokens: int


FIX_SYSTEM = SQL_SYSTEM + """
Your previous SQL query failed. You will get the question, the failed query
and the error message. Find the mistake and return ONE corrected SQLite
SELECT query only."""


def table_ddl():
    con = connect_readonly()
    rows = con.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
    con.close()
    return dict(rows)                    # {"Album": "CREATE TABLE ...", ...}


TABLES = table_ddl()
TABLE_LIST = "Tables: " + ", ".join(TABLES)
SMALL_SYSTEM = SQL_SYSTEM.replace(SCHEMA, TABLE_LIST + "\n(Column names are hidden. Guess the most likely "
                                  "column names. If you are wrong you will get the error and the real schema.)")
FIX_SMALL = FIX_SYSTEM.replace(SCHEMA, TABLE_LIST)    # fix call: no full schema in the system prompt


def relevant_schema(sql):
    """CREATE TABLE text only for the tables the failed SQL mentions."""
    used = [name for name in TABLES if re.search(rf"\b{name}\b", sql, re.I)]
    return "\n\n".join(TABLES[n] for n in (used or TABLES))


def write_sql(state):
    system = SMALL_SYSTEM if state["hide_columns"] else SQL_SYSTEM
    raw, t = ask(state["question"], system=system, model=state["model"])
    return {"sql": extract_sql(raw), "tries": 1, "tokens": t}


def run_sql(state):
    sql = state["sql"]
    if "CANNOT_ANSWER" in sql.upper():
        return {"rows": [], "error": ""}              # a refusal is not an error
    if not is_safe(sql):
        return {"rows": [], "error": "blocked: only one SELECT query is allowed"}
    con = connect_readonly()
    try:
        rows = con.execute(sql).fetchall()
    except Exception as e:
        return {"rows": [], "error": f"{type(e).__name__}: {e}"}
    finally:
        con.close()
    if not rows:
        return {"rows": [], "error": "the query returned no rows; check table names, filters and values"}
    return {"rows": rows, "error": ""}


def fix_sql(state):
    prompt = (f"Question: {state['question']}\n\n"
              f"Failed SQL:\n{state['sql']}\n\n"
              f"Error: {state['error']}\n\n")
    if state["hide_columns"]:
        prompt += f"Schema of the tables you used:\n{relevant_schema(state['sql'])}\n\n"
    prompt += "Write the corrected query."
    system = FIX_SMALL if state["hide_columns"] else FIX_SYSTEM
    raw, t = ask(prompt, system=system, model=state["model"])
    return {"sql": extract_sql(raw), "tries": state["tries"] + 1,
            "tokens": state["tokens"] + t}


def route(state):
    if state["error"] and state["tries"] < state["max_tries"]:
        return "fix_sql"
    return END


g = StateGraph(SQLState)
g.add_node("write_sql", write_sql)
g.add_node("run_sql", run_sql)
g.add_node("fix_sql", fix_sql)
g.add_edge(START, "write_sql")
g.add_edge("write_sql", "run_sql")
g.add_conditional_edges("run_sql", route, ["fix_sql", END])
g.add_edge("fix_sql", "run_sql")
app = g.compile()


def solve(question, model=MODEL, max_tries=3, hide_columns=False):
    """max_tries=1 means no self-correction."""
    state = app.invoke({"question": question, "model": model, "max_tries": max_tries,
                        "hide_columns": hide_columns,
                        "sql": "", "rows": [], "error": "", "tries": 0, "tokens": 0})
    return state


if __name__ == "__main__":
    for q in ["Which album has the most tracks?", "How many customers are from Canada?"]:
        s = solve(q)
        print(f"{q}\n  tries: {s['tries']}  error: {s['error'] or '-'}\n  sql: {s['sql']}\n  rows: {s['rows'][:3]}\n")