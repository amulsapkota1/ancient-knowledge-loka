import re
from aliases import resolve

RULES={
 'child_of':r'(?:the )?(?:son|daughter) of ',
 'rules':r'(?:the )?(?:king|queen|lord) of (?:the )?',
 'descended_from':r'born in the line of ',
 'epithet':r'(?:the )?(?:mighty|wise|illustrious|virtuous|valiant|powerful)\b',
}
def extract(p):
    for rel,pattern in RULES.items():
        tail='' if rel=='epithet' else r'([A-Z][a-z]+)\b'
        for m in re.finditer(r'\b([A-Z][a-z]+), ('+pattern+r')'+tail,p):
            a=resolve(m[1])
            if a:
                yield dict(subject=a,relation=rel,target=m[2].split()[-1] if rel=='epithet' else m[3],
                           start=m.start(),end=m.end(),anchor=m[0])
