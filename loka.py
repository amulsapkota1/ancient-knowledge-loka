import json
import sqlite3
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent

class Passage(BaseModel):
    id: str
    source: str
    locator: str = Field(min_length=1)
    excerpt: str = Field(min_length=1)

class Sample(BaseModel):
    entities: dict[str, tuple[str, Literal["individual", "group"]]]
    passages: list[Passage]
    claims: list[tuple[str, Literal["born_before", "listed_as"], str, str]]

def read(name):
    return json.loads((ROOT / "data" / name).read_text())

def build(db, raw=None):
    sample = Sample.model_validate(read("sample.json") if raw is None else raw)
    db.execute("PRAGMA foreign_keys=ON")
    with db:
        db.execute("BEGIN")
        for table in ("claim", "passage", "entity", "source"):
            db.execute(f"DROP TABLE IF EXISTS {table}")
        db.execute("CREATE TABLE source(id TEXT PRIMARY KEY, edition TEXT, url TEXT, rights TEXT)")
        db.execute("CREATE TABLE entity(id TEXT PRIMARY KEY, name TEXT, kind TEXT)")
        db.execute("CREATE TABLE passage(id TEXT PRIMARY KEY, source TEXT REFERENCES source(id), locator TEXT, excerpt TEXT)")
        db.execute("""CREATE TABLE claim(subject TEXT REFERENCES entity(id), predicate TEXT,
            object TEXT REFERENCES entity(id), evidence TEXT REFERENCES passage(id),
            CHECK(subject<>object), PRIMARY KEY(subject,predicate,object,evidence))""")
        db.executemany("INSERT INTO source VALUES(:id,:edition,:url,:rights)", read("sources.json"))
        db.executemany("INSERT INTO entity VALUES(?,?,?)", [(k,*v) for k,v in sample.entities.items()])
        db.executemany("INSERT INTO passage VALUES(:id,:source,:locator,:excerpt)", [p.model_dump() for p in sample.passages])
        db.executemany("INSERT INTO claim VALUES(?,?,?,?)", sample.claims)

QUERY = """SELECT a.name AS subject,c.predicate,b.name AS object,p.locator,p.excerpt,s.url
FROM claim c JOIN entity a ON a.id=c.subject JOIN entity b ON b.id=c.object
JOIN passage p ON p.id=c.evidence JOIN source s ON s.id=p.source"""

if __name__ == "__main__":
    with sqlite3.connect(ROOT / "loka.sqlite") as db:
        build(db)
        for row in db.execute(QUERY):
            print(*row[:4], sep=" | ")
