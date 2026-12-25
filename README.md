# llm-review-analyzer
**Live demo:** https://llm-review-analyzer.streamlit.app/ (ask the Chinook music store database in English)
LLM-based review analyzer for quick-commerce app reviews.
## Text-to-SQL agent (Chinook database)

Ask questions in English, get SQL + a short answer.

- **Safety:** 3 locks: prompt rules, `is_safe()` (single SELECT only), and a
  read-only SQLite connection (`mode=ro`). DELETE attempts are refused or blocked.
- **Ambiguity:** vague words (best, biggest, popular) make the answer state
  its assumption, e.g. "Taking 'best' as highest total spend: ...".
- **Evaluation:** `sql_eval.py` measures execution accuracy against hand-checked
  gold SQL (`gold.py`):

| Set | Execution accuracy |
|---|---|
| Easy (15 questions) | 100% |
| Hard (10 questions: multi-join, subqueries, percentages) | 90% raw, 100% after fixing 1 ambiguous question |
| Out-of-scope refusals | 2/2 |

Run: `python sql_eval.py` · Comparator tests: `python test_cmp.py`
## API

Run: `python -m uvicorn api:app --reload`, then open http://127.0.0.1:8000/docs

- `GET /health` -> `{"status": "ok"}`
- `POST /ask` with `{"question": "..."}` -> status (ok / refused / failed), answer, SQL,
  columns, rows, tries, tokens.
- Bad input (empty or over 300 characters) -> 422 before any LLM call.
  LLM provider down -> 503.

```bash
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" \
  -d '{"question": "How many tracks are in the Rock genre?"}'
```

## Tests

`pip install -r requirements-dev.txt`, then `python -m pytest -v`

30 tests run in a few seconds with no API calls: the LLM is faked with monkeypatch,
the database is real. They cover the SQL safety check, SQL extraction, the result
comparator, the agent's routing and fix loop, and the API (200 / 422 / 503).