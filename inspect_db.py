import sqlite3

DB_PATH = "grocery_data.db"

def inspect_db(path=DB_PATH, sample_rows=5):
    conn = sqlite3.connect(path)
    cur = conn.cursor()

    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [r[0] for r in cur.fetchall()]
    print(f"Tables: {tables}")

    for t in tables:
        print(f"\nTable: {t}")
        cur.execute(f"PRAGMA table_info({t});")
        cols = cur.fetchall()
        print("Columns:")
        for c in cols:
            print(" - ", c)

        cur.execute(f"SELECT * FROM {t} LIMIT {sample_rows};")
        rows = cur.fetchall()
        print(f"Sample rows (up to {sample_rows}):")
        for r in rows:
            print(r)

    conn.close()

if __name__ == '__main__':
    inspect_db()