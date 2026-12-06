from knowledge import mentions

def test_offsets():
    assert list(mentions('Then Ulupi met Arjuna.'))==[(5,10,'Ulupi'),(15,21,'Arjuna')]
