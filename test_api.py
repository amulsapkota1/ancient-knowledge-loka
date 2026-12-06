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
