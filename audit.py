"""Produce a review queue without promoting mentions to canonical people."""
import sqlite3
from loka import ROOT

def report(db):
    counts=db.execute('select relation,count(*) from edge group by relation order by relation').fetchall()
    flagged=db.execute("""select src,name,relation,section,n from edge join passage on pid=passage.rowid
        where review and relation!='listed_before' order by edge.rowid""").fetchall()
    lines=['# Week 1 source review','', '## Candidate relationships','']
    lines.extend(f'- {relation} — {count}' for relation,count in counts)
    lines.extend(['','## Mentions requiring identity review','',
        'The family passage describes 100 sons. The parser returns 102 entries. Keep all family links provisional until a reviewer checks token boundaries and repeated names. Do not merge by spelling.',
        '', '| Mention | Text | Candidate relation | Adi Parva block |',
        '|---|---|---|---|'])
    lines.extend(f'| {key} | {name} | {rel} | {s} ¶{n} |' for key,name,rel,s,n in flagged)
    lines.extend(['','## Coverage limits','',
        'Book II jumps from LXVI to LXVIII. Preserve the printed labels until another edition resolves the gap. The two enumerations do not establish a complete genealogy. Only the separately curated profile is intended for game import.'])
    return '\n'.join(lines)+'\n'

if __name__=='__main__':
    with sqlite3.connect((ROOT/'volume.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        (ROOT/'REVIEW.md').write_text(report(db))
