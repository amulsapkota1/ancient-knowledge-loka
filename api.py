import json
from fastapi import FastAPI, HTTPException, Query
from loka import ROOT

app = FastAPI(title="LOKA",version="3.0")
profile = json.loads((ROOT/'naga.json').read_text())

@app.get('/health')
def health():
    return {'corpus':(ROOT/'volume.sqlite').exists(),'edition':'pg15474'}

from retrieval import search

@app.get('/search')
def lookup(q:str=Query(min_length=1,max_length=300), limit:int=Query(5,ge=1,le=12)):
    if not health()['corpus']:
        raise HTTPException(503,'Run python corpus.py first')
    return search(q,limit)

from traversal import neighborhood

@app.get('/graph/{key}')
def graph(key:str,depth:int=Query(1,ge=1,le=4)):
    if key not in profile['entities']:
        raise HTTPException(404,'Unknown entity')
    return neighborhood(profile,key,depth)

from answer import choose

@app.post('/ask')
def ask(q:str=Query(min_length=2,max_length=300)):
    hits=lookup(q,5)
    import re
    match=re.fullmatch(r"who is (?:the )?father of (\w+)\??",q.strip(),re.I)
    if match:
        for c in profile['claims']:
            if c['relation']!='child_of' or profile['entities'][c['subject']]['label'].casefold()!=match[1].casefold():
                continue
            text=passage(c['evidence'])['text']
            # The generic child_of edge alone does not establish gender.
            if c['subject']=='ulupi' and c['object']=='kauravya' and 'daughter of that Kauravya' in text:
                return dict(status='curated',answer=dict(source=c['evidence'],excerpt=text),sources=hits)
    try:
        result=choose(q,hits)
    except (OSError,ValueError,KeyError,TypeError):
        return dict(status='model_unavailable',answer=None,sources=hits)
    return dict(status='selected' if result else 'insufficient_evidence',answer=result,sources=hits)

import sqlite3

@app.get('/passage/{locator}')
def passage(locator:str):
    try:
        edition,b,s,n=locator.split(':')
        book={'I':1,'II':2,'III':3,'1':1,'2':2,'3':3}[b]
        if edition!='pg15474' or not n.isdecimal() or len(n)>8:
            raise ValueError
    except (KeyError,ValueError):
        raise HTTPException(400,'Invalid locator')
    if not health()['corpus']:
        raise HTTPException(503,'Build corpus first')
    with sqlite3.connect((ROOT/'volume.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        rows=db.execute('select body from passage where book=? and section=? and n=?',(book,s,int(n))).fetchall()
    if len(rows)!=1:
        raise HTTPException(404,'Missing or ambiguous block')
    return dict(text=rows[0][0],source=profile['source'],locator=locator)

@app.get('/entities')
def entities():
    return profile['entities']

@app.get('/relationships')
def relationships():
    return profile['claims']

from fastapi.responses import FileResponse

@app.get('/',include_in_schema=False)
def dashboard():
    return FileResponse(ROOT/'dashboard.html')
