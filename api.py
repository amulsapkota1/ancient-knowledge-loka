import json
from fastapi import FastAPI, HTTPException, Query
from loka import ROOT

app = FastAPI(title="LOKA",version="3.0")
profile = json.loads((ROOT/'naga.json').read_text())

@app.get('/health')
def health():
    return {'corpus':(ROOT/'volume.sqlite').exists(),'edition':'pg15474'}
