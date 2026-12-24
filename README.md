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