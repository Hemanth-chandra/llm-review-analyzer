def same_value(a, b):
    """True if two cells mean the same thing."""
    if isinstance(a, int) and isinstance(b, int):
        return a == b                                   # counts must be exact
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= max(0.01, 0.001 * abs(b))  # small rounding is OK
    return str(a).strip().lower() == str(b).strip().lower()

def row_contains(pred_row, gold_row):
    """Every gold value appears in the predicted row (extra columns are OK)."""
    left = list(pred_row)
    for g in gold_row:
        hit = next((p for p in left if same_value(p, g)), None)
        if hit is None:
            break
        left.remove(hit)
    else:
        return True
    # model joined columns: ("Jane Peacock", 21) vs ("Jane", "Peacock")
    pred_text = [str(p) for p in pred_row if isinstance(p, str)]
    if len(pred_text) < len(gold_row) and all(isinstance(g, str) for g in gold_row):
        text = " ".join(pred_text).lower()
        return all(g.lower() in text for g in gold_row)
    return False

def results_match(pred_rows, gold_rows, ordered=False):
    if len(pred_rows) != len(gold_rows):
        return False
    if ordered:
        return all(row_contains(p, g) for p, g in zip(pred_rows, gold_rows))
    left = list(pred_rows)
    for g in gold_rows:
        hit = next((p for p in left if row_contains(p, g)), None)
        if hit is None:
            return False
        left.remove(hit)
    return True