from knowledge import mentions

def test_offsets():
    assert list(mentions('Then Ulupi met Arjuna.'))==[(5,10,'Ulupi'),(15,21,'Arjuna')]

from aliases import resolve

def test_aliases():
    assert {resolve(t) for t in ['Nāga','Nagas','नाग']}=={'Nāga'}
    assert resolve('Kṛṣṇa')=='Krishna'
    assert resolve('Karna') is None
