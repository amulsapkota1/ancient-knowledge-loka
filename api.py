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
    try:
        result=choose(q,hits)
    except (OSError,ValueError,KeyError,TypeError):
        return dict(status='model_unavailable',answer=None,sources=hits)
    return dict(status='selected' if result else 'insufficient_evidence',answer=result,sources=hits)
