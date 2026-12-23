from sql_agent import fix_sql, run_sql

state = {"question": "Which album has the most tracks?",
         "model": "openai/gpt-oss-20b",
         "sql": "SELECT al.Titel FROM Track t JOIN Album al ON t.AlbumId = al.AlbumId "
                "GROUP BY al.AlbumId ORDER BY COUNT(*) DESC LIMIT 1",
         "error": "OperationalError: no such column: al.Titel",
         "tries": 1, "tokens": 0}

new = fix_sql(state)
print(new["sql"], "| tries", new["tries"])
print(run_sql({**state, **new}))