from cmp import same_value, results_match

assert same_value(1297, 1297)
assert not same_value(1300, 1297)            # counts exact
assert same_value(30.5, 30.52)               # small rounding OK
assert results_match([("b",), ("a",)], [("a",), ("b",)])
assert not results_match([("b",), ("a",)], [("a",), ("b",)], ordered=True)
assert results_match([(6, "Helena", "Holý", 49.62)], [("Helena", "Holý")])
assert not results_match([("Rock and Roll",)], [("Rock",)])
assert results_match([("Jane Peacock", 21)], [("Jane", "Peacock")])
print("all 8 tests passed")