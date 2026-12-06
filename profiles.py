import json
from aliases import resolve,LABELS
from knowledge import ROOT,passages,mentions
from claims import extract
from validate_claims import validate

def build(blocks):
    data={k:dict(forms=v.split(),mentions=[],claims=[]) for k,v in LABELS.items()}
    for loc,p in blocks:
        for a,b,name in mentions(p):
            label=resolve(name)
            if label:
                data[label]['mentions'].append([loc,a,b,name])
        for row in extract(p):
            data[row['subject']]['claims'].append(dict(validate(row,p),source=loc,
                context=p[max(0,row['start']-75):row['end']+75]))
    return data

if __name__=='__main__':
    data=build(passages())
    raw=json.dumps(data,ensure_ascii=False)
    (ROOT/'profiles.json').write_text(raw)
    html=(ROOT/'profiles.template.html').read_text().replace('/*DATA*/',raw.replace('<','\\u003c'))
    (ROOT/'profiles.html').write_text(html)
    print({k:(len(v['mentions']),len(v['claims'])) for k,v in data.items()})
