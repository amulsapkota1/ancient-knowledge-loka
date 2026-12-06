"""Compile a small curated graph without copying passage text to clients."""
import json
import sqlite3
from loka import ROOT, read

def compile_profile(db, spec):
    def cite(section, n, anchor):
        rows = db.execute("SELECT body FROM passage WHERE book=1 AND section=? AND n=?",
                          (section,n)).fetchall()
        if len(rows)!=1 or anchor not in rows[0][0]:
            raise ValueError(f'Unresolved anchor at I.{section}.{n}: {anchor}')
        return f'pg15474:I:{section}:{n}'

    nodes = {key:dict(label=name,kind=kind) for key,(name,kind) in spec['entities'].items()}
    for key,(name,term,section,n) in spec['groups'].items():
        nodes[key]=dict(label=name,kind='group',edition_term=term,
                        mention=cite(section,n,term))
    for node in nodes.values():
        if node['kind'] not in spec['kinds']:
            raise ValueError('Unknown kind')
    claims=[]
    for a,r,b,s,n,anchor in spec['claims']:
        if [nodes[a]['kind'],nodes[b]['kind']] != spec['relations'][r]:
            raise ValueError(f'Invalid endpoints for {r}')
        claims.append(dict(subject=a,relation=r,object=b,evidence=cite(s,n,anchor)))
    return dict(version=spec['version'],source=next(x for x in read('sources.json') if x['id']=='pg15474'),
                focus='naga',entities=nodes,claims=claims,
                unknown_attributes=['universal appearance','lifespan','inherent abilities'])

if __name__=='__main__':
    with sqlite3.connect((ROOT/'volume.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        profile=compile_profile(db,read('ontology.json'))
    (ROOT/'naga.json').write_text(json.dumps(profile,ensure_ascii=False,indent=2)+'\n')
