"""Build a separate, reproducible index of Ganguli's first volume."""
import hashlib, json, re, sqlite3, sys
from pathlib import Path
from collections import Counter
from loka import ROOT

DB = ROOT/'volume.sqlite'
def paragraphs(text):
    book = section = None
    for line, block in enumerate(re.split(r'\n[ \t]*\n+', text)):
        p = ' '.join(block.split())
        if re.fullmatch(r'BOOK [123]',p):
            book, section, seq = int(p[-1]), None, 0
        elif re.fullmatch(r'(?:THE )?END OF (ADI|SABHA|VANA) PARVA',p.upper()):
            section = None
        elif book and re.fullmatch('SECTION [IVXLCDM]+',p.upper()):
            section = p.split()[1]
            seq += 1
            n = 0
        elif section and p:
            n += 1
            yield book,seq,section,n,p

def extract(db):
    rows=[]
    for label,section,anchor,hub,relation in [
        ('serpent','XXXV','Sesha was born first','Serpents','listed_as'),
        ('son','CXVII','birth, are Duryodhana','Dhritarashtra','son_of')]:
        [(pid,p)] = db.execute('select rowid,body from passage where book=1 and section=? and instr(body,?)',(section,anchor))
        if label=='serpent':
            names=['Sesha','Vasuki']+re.sub(r'\b(and |the serpent )','',p.split('(Then were born) ')[1].rstrip('.')).split(', ')
        else:
            part=p.split('birth, are ')[1].split('. Besides')[0]
            names=re.findall('[A-Z][a-z]+',part)
        counts=Counter(names)
        for i,name in enumerate(names):
            assert re.fullmatch('[A-Z][A-Za-z ]*',name)
            flag=counts[name]>1 or ' ' in name or name in ('Duhsala','Dhirghalochana','Pramatha')
            key=f'{label}-{i+1}'
            rows.append((key,name,relation,label,hub,pid,flag))
            if i:
                rows.append((f'{label}-{i}',names[i-1],'listed_before',key,name,pid,flag or prev))
            prev=flag
    return rows

def build():
    raw=(ROOT/'data/pg15474.txt').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=(ROOT/'data/checksum').read_text().split()[0]:
        raise ValueError('Edition changed. Review before rebuilding.')
    with sqlite3.connect(DB) as db:
        db.execute('begin')
        for table in ('search','edge','passage'):
            db.execute('drop table if exists '+table)
        db.execute('create table passage(book int,seq int,section text,n int,body text,unique(book,seq,n))')
        db.executemany('insert into passage values(?,?,?,?,?)',paragraphs(raw.decode().replace('\r','')))
        db.execute('create virtual table search using fts5(body,content=passage)')
        db.execute("insert into search(search) values('rebuild')")
        edges=extract(db)
        db.execute('create table edge(src,name,relation,dst,target,pid,review)')
        db.executemany('insert into edge values(?,?,?,?,?,?,?)',edges)
        print(db.execute('select book,max(seq),count(*) from passage group by book').fetchall())
        print(len(set(x[0] for x in edges)),len(edges),sum(x[-1] for x in edges))
        evidence={i:f'Book I · §{s} · ¶{n} — {p}' for i,s,n,p in db.execute('select rowid,section,n,body from passage where rowid in (select pid from edge)')}
        for excerpt in json.loads((ROOT/'data/sample.json').read_text())['passages']:
            assert any(excerpt['excerpt'] in p for p in evidence.values())
        html=(ROOT/'viewer.html').read_text().replace('/*DATA*/',json.dumps([edges,evidence]).replace('<','\\u003c'))
        (ROOT/'graph.html').write_text(html)

if __name__=='__main__':
    if len(sys.argv)==1:
        build()
    else:
        with sqlite3.connect(DB) as db:
            for row in db.execute("""select book,section,n,snippet(search,0,'[',']','…',18)
              from search join passage on passage.rowid=search.rowid where search match ? order by rank limit 12""",
              ('"'+ ' '.join(sys.argv[1:]).replace('"','""')+'"',)):
                print(*row)
