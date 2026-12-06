from fastapi.testclient import TestClient
from api import app

client=TestClient(app)

def test_health():
    assert client.get('/health').json()['edition']=='pg15474'
