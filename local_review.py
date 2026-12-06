"""Optional loopback-only evidence check on a single candidate."""
import json
import urllib.request
from knowledge import passages
from claims import extract

def review(anchor):
    payload=dict(model='qwen2.5-coder:7b',stream=False,format={'type':'object','properties':{'anchor':{'type':'string','enum':[anchor]},'relation':{'type':'string','enum':['rules','child_of','descended_from','epithet','unclear']}},'required':['anchor','relation']},
                 options=dict(temperature=0,num_predict=120),
                 prompt='King of means rules. Son or daughter of means child_of. Copy the following phrase exactly into JSON field anchor and classify into field relation as rules, child_of, descended_from, epithet or unclear. Phrase: '+anchor)
    req=urllib.request.Request('http://127.0.0.1:11434/api/generate',
                               json.dumps(payload).encode(),{'Content-Type':'application/json'})
    with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=180) as res:
        result=json.loads(json.load(res)['response'])
    if result.get('anchor')!=anchor or result.get('relation') not in ('rules','child_of','descended_from','epithet','unclear'):
        raise ValueError('Unverified model response')
    return result

if __name__=='__main__':
    for loc,p in passages():
        for row in extract(p):
            if row['anchor']=='Kauravya, the king of the Nagas':
                result=review(row['anchor'])
                print(loc,result,'agreement' if result['relation']==row['relation'] else 'DISAGREEMENT: manual review required')
                raise SystemExit
    raise SystemExit('Example unavailable')
