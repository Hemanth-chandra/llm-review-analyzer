import pytest
from cmp import results_match, same_value


def test_counts_must_be_exact():
    assert same_value(1297, 1297)
    assert not same_value(1300, 1297)


def test_small_float_rounding_is_ok():
    assert same_value(30.5, 30.52)


@pytest.mark.parametrize("pred, gold, ordered, expected", [
    ([("b",), ("a",)], [("a",), ("b",)], False, True),          # order ignored
    ([("b",), ("a",)], [("a",), ("b",)], True, False),          # order matters
    ([(6, "Helena", "Holý", 49.62)], [("Helena", "Holý")], False, True),   # extra columns
    ([("Jane Peacock", 21)], [("Jane", "Peacock")], False, True),          # joined name
    ([("Rock and Roll",)], [("Rock",)], False, False),          # no substring match
    ([("Rock",)], [("Rock",), ("Latin",)], False, False),       # row count
])
def test_results_match(pred, gold, ordered, expected):
    assert results_match(pred, gold, ordered) == expected