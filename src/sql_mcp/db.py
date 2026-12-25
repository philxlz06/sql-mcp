import sqlite3
import time
from pathlib import Path

DB_PATH = Path("data/chinook.db")
MAX_ROWS = 100
TIMEOUT_SECONDS = 5.0


def fetch(
    sql: str,
    params: tuple = (),
    max_rows: int = MAX_ROWS,
    timeout: float = TIMEOUT_SECONDS,
) -> dict:
    """Run SQL on a read-only connection, with a row cap and a timeout."""
    # mode=ro: SQLite itself refuses any write
    conn = sqlite3.connect(f"{DB_PATH.resolve().as_uri()}?mode=ro", uri=True)

    # SQLite calls this every 1000 internal steps. Returning True stops the query.
    deadline = time.monotonic() + timeout
    conn.set_progress_handler(lambda: time.monotonic() > deadline, 1000)

    try:
        cursor = conn.execute(sql, params)
        rows = cursor.fetchmany(max_rows + 1)  # one extra tells us if there's more
        columns = [col[0] for col in cursor.description or []]
    except sqlite3.OperationalError as error:
        if "interrupted" in str(error):
            raise TimeoutError(f"Query took longer than {timeout} seconds") from error
        raise
    finally:
        conn.close()

    return {
        "columns": columns,
        "rows": [list(row) for row in rows[:max_rows]],
        "truncated": len(rows) > max_rows,
    }