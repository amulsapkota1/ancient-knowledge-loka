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
