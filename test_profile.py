import sqlite3
import pytest
from loka import ROOT, read
from profile_export import compile_profile

def test_committed_profile():
    profile=read_profile()
    assert len(profile['claims'])==8
    assert all(c['evidence'].startswith('pg15474:I:') for c in profile['claims'])
    assert 'airavata_serpent' not in profile['entities']
    assert sum(n['kind']=='group' for n in profile['entities'].values())==6

def read_profile():
    import json
    return json.loads((ROOT/'naga.json').read_text())

def test_export(tmp_path,monkeypatch):
    import corpus
    if not (ROOT/'data/pg15474.txt').exists():
        pytest.skip('Gutenberg download required')
    monkeypatch.setattr(corpus,'DB',tmp_path/'test.sqlite')
    monkeypatch.setattr(corpus,'ROOT',tmp_path)
    for name in ['data','viewer.html']:
        (tmp_path/name).symlink_to(ROOT/name)
    corpus.build()
    with sqlite3.connect(corpus.DB) as db:
        spec=read('ontology.json')
        assert compile_profile(db,spec)==read_profile()
        spec['claims'][0][2]='ulupi'
        with pytest.raises(ValueError,match='endpoints'):
            compile_profile(db,spec)
        spec=read('ontology.json')
        spec['claims'][0][-1]='missing quote'
        with pytest.raises(ValueError,match='anchor'):
            compile_profile(db,spec)
