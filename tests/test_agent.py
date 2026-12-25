import sql_agent
from sql_agent import route, run_sql, solve


def state(**kw):
    base = {"question": "q", "model": "m", "max_tries": 3, "hide_columns": False,
            "sql": "", "rows": [], "error": "", "tries": 1, "tokens": 0}
    base.update(kw)
    return base


def test_run_sql_good_query():
    out = run_sql(state(sql="SELECT COUNT(*) FROM Customer"))
    assert out == {"rows": [(59,)], "error": ""}


def test_run_sql_bad_column_is_an_error():
    out = run_sql(state(sql="SELECT Titel FROM Album"))
    assert "no such column" in out["error"]


def test_run_sql_refusal_is_not_an_error():
    assert run_sql(state(sql="SELECT 'CANNOT_ANSWER';"))["error"] == ""


def test_run_sql_blocks_delete():
    assert "blocked" in run_sql(state(sql="DELETE FROM Customer"))["error"]


def test_route():
    assert route(state(error="boom", tries=1)) == "fix_sql"
    assert route(state(error="boom", tries=3)) == sql_agent.END      # give up
    assert route(state(error="", tries=1)) == sql_agent.END          # success


def test_fix_loop_with_fake_model(monkeypatch):
    replies = iter(["SELECT Titel FROM Album LIMIT 1",     # first try: typo
                    "SELECT Title FROM Album LIMIT 1"])    # fix: correct
    monkeypatch.setattr(sql_agent, "ask", lambda prompt, **kw: (next(replies), 10))
    s = solve("first album title?", max_tries=3)
    assert s["tries"] == 2
    assert s["error"] == ""
    assert s["rows"] == [("For Those About To Rock We Salute You",)]
    assert s["tokens"] == 20