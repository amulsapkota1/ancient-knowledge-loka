"""Mention-level extraction. Offsets refer to normalized Gutenberg blocks."""
import re
import sqlite3
from loka import ROOT

def passages():
    with sqlite3.connect((ROOT/'volume.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        for b,seq,s,n,p in db.execute('select * from passage order by book,seq,n'):
            yield f'pg15474:{b}:{s}:{n}',p

STOP=set('The A And He She It Then Thus But For When In To With Of At His Her That This They On Thou What How From Who Having As If There All Let Now My By An After I Be So We You Thy Him Their One These Those Upon Indeed Such Said Parva Continued'.split())

def mentions(p):
    for m in re.finditer(r"\b[A-ZĀŚ][a-zāīūṣṇśṛḍṭñṅ]+\b",p):
        if m[0] not in STOP:
            yield m.start(),m.end(),m[0]

if __name__=='__main__':
    from collections import Counter
    counts=Counter(name for _,p in passages() for _,_,name in mentions(p))
    print(counts.total(), 'candidate mentions', counts.most_common(10))
