
import sqlite3
import os
DB = os.environ.get("SQL_DB", "data/chinook.db")      # which database the model sees

def connect_readonly():
    return sqlite3.connect(f"file:{DB}?mode=ro", uri=True)

def get_schema():
    con = connect_readonly()
    rows = con.execute("SELECT sql FROM sqlite_master WHERE type='table'").fetchall()
    con.close()
    return "\n\n".join(r[0] for r in rows)


if __name__ == "__main__":
    con = connect_readonly()

    tables = [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )]

    for t in tables:
        cols = [c[1] for c in con.execute(f"PRAGMA table_info('{t}')")]
        count = con.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0]
        print(f"{t:14} {count:5} rows | {', '.join(cols)}")

    print("\nSchema text length:", len(get_schema()), "characters")

    # my gold queries
    print("\nQ1:", con.execute("""
        SELECT COUNT(*) FROM Customer;
    """).fetchall())

    print("Q2:", con.execute("""
        SELECT Artist.Name, COUNT(Album.AlbumId) AS total_albums
        FROM Artist
        JOIN Album ON Artist.ArtistId = Album.ArtistId
        GROUP BY Artist.ArtistId, Artist.Name
        ORDER BY total_albums DESC
        LIMIT 5;
    """).fetchall())

    print("Q3:", con.execute("""
        SELECT BillingCountry, ROUND(SUM(Total), 2) AS revenue
        FROM Invoice
        GROUP BY BillingCountry
        ORDER BY revenue DESC
        LIMIT 3;
    """).fetchall())

    con.close()
