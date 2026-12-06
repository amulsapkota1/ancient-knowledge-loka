from pathlib import Path
import pytest
import sqlite3
import corpus

def test_volume(tmp_path,monkeypatch):
    if not (corpus.ROOT/'data/pg15474.txt').exists():
        pytest.skip('Download Gutenberg 15474 as described in README')
    monkeypatch.setattr(corpus,'DB',tmp_path/'index.sqlite')
    monkeypatch.setattr(corpus,'ROOT',tmp_path)
    for name in ['data','viewer.html']:
        (tmp_path/name).symlink_to(Path(corpus.__file__).parent/name)
    corpus.build()
    with sqlite3.connect(corpus.DB) as db:
        assert db.execute('select max(seq) from passage group by book').fetchall()==[(236,),(79,),(313,)]
        assert db.execute("select count(*) from search where search match 'Vasuki'").fetchone()[0]>0
        assert db.execute('select count(*) from edge join passage on pid=passage.rowid where instr(body,name)>0').fetchone()[0]==356
        assert db.execute("select count(distinct src) from edge where name='Karna' and review=1").fetchone()[0]==2
        assert not db.execute("select 1 from passage where body='FOOTNOTES'").fetchall()
        from audit import report
        assert report(db)==(Path(__file__).parent/'REVIEW.md').read_text()
