import pytest
from validate_claims import validate
from claims import extract

def test_support():
    p='Ulupi, the daughter of Kauravya'
    row=next(extract(p))
    assert validate(row,p)['support']==3
    with pytest.raises(ValueError):
        validate(dict(row,target='Arjuna'),p)
