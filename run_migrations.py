import pathlib
import sqlite3


def apply_migrations(db_path: str, migrations_dir: str = "migrations") -> None:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON")
    for path in sorted(pathlib.Path(migrations_dir).glob("*.sql")):
        cur.executescript(path.read_text(encoding="utf-8"))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    apply_migrations("deanery.db")
    print("Migrations applied.")
