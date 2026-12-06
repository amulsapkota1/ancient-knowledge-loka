from fastapi.testclient import TestClient
from api import app

client=TestClient(app)

def test_health():
    assert client.get('/health').json()['edition']=='pg15474'

import pytest
from loka import ROOT
corpus=pytest.mark.skipif(not (ROOT/'volume.sqlite').exists(),reason='Build volume first')

@corpus
def test_search():
    assert client.get('/search',params={'q':'Ulupi Kauravya'}) .json()[0]['source'].startswith('pg15474:1:CCXVI:')
    assert client.get('/search?q=zzzzxxxyyy').json()==[]
    assert client.get('/search?q=a&limit=0').status_code==422

def test_graph():
    assert 'naga' not in client.get('/graph/ulupi').json()['nodes']
    assert client.get('/graph/ulupi?depth=2').json()['nodes']['naga']['distance']==2
    assert client.get('/graph/missing').status_code==404

def test_ask(monkeypatch):
    import api
    monkeypatch.setattr(api,'lookup',lambda q,k:[])
    assert client.post('/ask?q=unanswerable').json()['answer'] is None

@corpus
def test_citations():
    for b in ['I','1']:
        assert 'daughter of that Kauravya' in client.get(f'/passage/pg15474:{b}:CCXVI:4').json()['text']

def test_game():
    nodes=client.get('/entities').json()
    assert all(r['subject'] in nodes and r['object'] in nodes for r in client.get('/relationships').json())

def test_dashboard():
    assert 'Explore the passages' in client.get('/').text

@corpus
def test_family():
    r=client.post('/ask',params={'q':'Who is the father of Ulupi?'}).json()
    assert 'daughter of that Kauravya' in r['answer']['excerpt']
