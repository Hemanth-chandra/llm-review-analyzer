import sys
import time
from llm import MODEL
from text_to_sql import is_safe
from schema import connect_readonly
from gold import GOLD, GOLD_HARD
from cmp import results_match
from sql_agent import solve


def run(sql):
    con = connect_readonly()
    try:
        return con.execute(sql).fetchall()       # all rows (no 20 limit)
    finally:
        con.close()


def check(item, sql):
    """Returns (passed, reason)."""
    if item["sql"] is None:                      # out-of-scope question
        if "CANNOT_ANSWER" in sql:
            return True, "refused"
        return False, "should have refused"
    if not is_safe(sql):
        return False, "blocked by is_safe"
    try:
        pred = run(sql)
    except Exception as e:
        return False, f"SQL error: {e}"
    if results_match(pred, run(item["sql"]), item["ordered"]):
        return True, "same result"
    return False, f"wrong result: {pred[:3]}"


def evaluate(items, model=MODEL, max_tries=1, hide_columns=False):
    passed = answerable = refused = refusals = tokens_used = 0
    needed_fix = fixed = 0
    failures = []
    for i, item in enumerate(items, 1):
        s = solve(item["q"], model=model, max_tries=max_tries, hide_columns=hide_columns)
        sql = s["sql"]
        tokens_used += s["tokens"]
        ok, reason = check(item, sql)
        if s["tries"] > 1:
            needed_fix += 1
            fixed += ok
        if item["sql"] is None:
            refusals += 1
            refused += ok
        else:
            answerable += 1
            passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {i:2}. {item['q']}  ({reason}, tries {s['tries']})")
        if not ok:
            failures.append((i, item["q"], sql, reason))
        time.sleep(1)                            # stay under Groq rate limits

    print(f"\nModel: {model} | max tries: {max_tries} | hide columns: {hide_columns}")
    print(f"Execution accuracy: {passed}/{answerable} = {100 * passed / answerable:.1f}%")
    print(f"Refusals: {refused}/{refusals}")
    print(f"Self-correction: {needed_fix} needed a fix, {fixed} of them passed")
    print(f"Tokens: {tokens_used} total, {tokens_used // len(items)} per question")
    for i, q, sql, reason in failures:
        print(f"\n--- {i}. {q}\n{sql}\n-> {reason}")


if __name__ == "__main__":
    # usage: python sql_eval.py [easy|hard|all] [model] [max_tries] [hide]
    which = sys.argv[1] if len(sys.argv) > 1 else "hard"
    model = sys.argv[2] if len(sys.argv) > 2 else MODEL
    tries = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    hide = len(sys.argv) > 4 and sys.argv[4] == "hide"
    items = {"easy": GOLD, "hard": GOLD_HARD, "all": GOLD + GOLD_HARD}[which]
    evaluate(items, model, tries, hide)