from knowledge import mentions

def test_offsets():
    assert list(mentions('Then Ulupi met Arjuna.'))==[(5,10,'Ulupi'),(15,21,'Arjuna')]

from aliases import resolve

def test_aliases():
    assert {resolve(t) for t in ['Nāga','Nagas','नाग']}=={'Nāga'}
    assert resolve('Kṛṣṇa')=='Krishna'
    assert resolve('Karna') is None

from claims import extract

def test_rules():
    p='Ulupi, the daughter of Kauravya. Arjuna, the mighty warrior.'
    rows=list(extract(p))
    assert [r['target'] for r in rows]==['Kauravya','mighty']
    assert all(p[r['start']:r['end']]==r['anchor'] for r in rows)

def test_profile():
    from profiles import build
    d=build([('example','Kauravya, the king of the Nagas')])
    assert d['Nāga']['mentions'][0][-1]=='Nagas'
    assert d['Kauravya']['claims'][0]['status']=='needs_review'
