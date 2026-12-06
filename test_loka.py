import sqlite3
import pytest
from loka import build, read, QUERY

def test_rebuild():
    db = sqlite3.connect(":memory:")
    for _ in range(2):
        build(db)
        rows = db.execute(QUERY).fetchall()
        assert len(rows) == 6 and all(all(r) for r in rows)
        assert ("Sesha","born_before","Vasuki") in [r[:3] for r in rows]

@pytest.mark.parametrize("index",[0,2,3])
def test_rollback(index):
    db = sqlite3.connect(":memory:")
    build(db)
    raw = read("sample.json")
    raw["claims"][0][index] = "unknown"
    with pytest.raises(sqlite3.IntegrityError):
        build(db, raw)
    assert len(db.execute(QUERY).fetchall()) == 6
