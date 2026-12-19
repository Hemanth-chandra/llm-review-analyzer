
import time
from llm import ask
from text_to_sql import SQL_SYSTEM, extract_sql, is_safe
from schema import connect_readonly
from gold import GOLD, GOLD_HARD
from cmp import results_match


def run(sql):
    con = connect_readonly()
    try:
        return con.execute(sql).fetchall()
    finally:
        con.close()


def generate_sql(question):
    raw, tokens = ask(question, system=SQL_SYSTEM)
    return extract_sql(raw), tokens


def check(item, sql):
    if item["sql"] is None:
        if "CANNOT_ANSWER" in sql:
            return True, "refused"
        return False, "should have refused"

    if not is_safe(sql):
        return False, "blocked by is_safe"

    try:
        pred = run(sql)
    except Exception as e:
        return False, f"SQL error: {e}"

    gold_rows = run(item["sql"])

    if results_match(pred, gold_rows, item["ordered"]):
        return True, "same result"

    return False, f"wrong result: {pred[:3]}"


def evaluate(dataset):
    passed = answerable = refused = refusals = tokens_used = 0
    failures = []

    for i, item in enumerate(dataset, 1):
        sql, t = generate_sql(item["q"])
        tokens_used += t

        ok, reason = check(item, sql)

        if item["sql"] is None:
            refusals += 1
            refused += ok
        else:
            answerable += 1
            passed += ok

        print(f"{'PASS' if ok else 'FAIL'}  {i:2}. {item['q']}  ({reason})")

        if not ok:
            failures.append((i, item["q"], sql, reason))

        time.sleep(1)

    accuracy = passed / answerable * 100 if answerable else 0

    print(f"\nExecution accuracy: {passed}/{answerable} = {accuracy:.1f}%")
    print(f"Refusals: {refused}/{refusals}")
    print(f"Tokens: {tokens_used} total, {tokens_used // len(dataset) if dataset else 0} per question")

    for i, q, sql, reason in failures:
        print(f"\n--- {i}. {q}\n{sql}\n-> {reason}")


if __name__ == "__main__":
    print("=== Easy set")
    evaluate(GOLD)

    print("\n=== Hard set")
    evaluate(GOLD_HARD)
