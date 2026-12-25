import pytest
from text_to_sql import extract_sql, is_safe


@pytest.mark.parametrize("sql", [
    "SELECT COUNT(*) FROM Customer",
    "select Name from Artist;",                      # trailing ; is fine
    "WITH t AS (SELECT 1) SELECT * FROM t",
])
def test_is_safe_allows_single_select(sql):
    assert is_safe(sql)


@pytest.mark.parametrize("sql", [
    "DELETE FROM Customer",
    "DROP TABLE Album",
    "SELECT 1; DELETE FROM Customer",                # second statement hidden
    "UPDATE Invoice SET Total = 0",
])
def test_is_safe_blocks_everything_else(sql):
    assert not is_safe(sql)


def test_extract_sql_strips_code_fence():
    raw = "Here you go:\n```sql\nSELECT 1\n```\nDone."
    assert extract_sql(raw) == "SELECT 1"


def test_extract_sql_plain_text():
    assert extract_sql("  SELECT 1  ") == "SELECT 1"