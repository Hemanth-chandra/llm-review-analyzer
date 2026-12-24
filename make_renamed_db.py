import shutil
import sqlite3

SRC, DST = "data/chinook.db", "data/chinook_renamed.db"

# columns the hard questions need, renamed to names a model cannot "remember"
RENAMES = [
    ("Invoice", "Total", "amount_usd"),
    ("Invoice", "BillingCountry", "bill_ctry"),
    ("Invoice", "InvoiceDate", "issued_on"),
    ("Customer", "SupportRepId", "agent_ref"),
    ("Employee", "ReportsTo", "boss_id"),
    ("InvoiceLine", "UnitPrice", "price_each"),
    ("InvoiceLine", "Quantity", "qty"),
    ("Track", "Milliseconds", "duration_ms"),
    ("Genre", "Name", "genre_label"),
    ("Artist", "Name", "artist_label"),
]

if __name__ == "__main__":
    shutil.copy(SRC, DST)
    con = sqlite3.connect(DST)
    for table, old, new in RENAMES:
        con.execute(f'ALTER TABLE "{table}" RENAME COLUMN "{old}" TO "{new}"')
    con.commit()

    # check: same data, new names
    print(con.execute("SELECT bill_ctry, ROUND(SUM(amount_usd), 2) FROM Invoice "
                      "GROUP BY bill_ctry ORDER BY 2 DESC LIMIT 1").fetchall())
    print([r[1] for r in con.execute("PRAGMA table_info(Invoice)")])
    con.close()