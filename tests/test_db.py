import sqlite3

import pytest

from sql_mcp import db


def test_reads_rows():
    result = db.fetch("SELECT Name FROM Artist WHERE ArtistId = ?", (1,))
    assert result == {"columns": ["Name"], "rows": [["AC/DC"]], "truncated": False}


def test_write_is_refused():
    with pytest.raises(sqlite3.OperationalError, match="readonly"):
        db.fetch("DELETE FROM Artist")


def test_row_cap():
    result = db.fetch("SELECT * FROM Track", max_rows=10)
    assert len(result["rows"]) == 10
    assert result["truncated"] is True


def test_slow_query_times_out():
    forever = """
        WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n)
        SELECT COUNT(*) FROM n
    """
    with pytest.raises(TimeoutError):
        db.fetch(forever, timeout=0.2)