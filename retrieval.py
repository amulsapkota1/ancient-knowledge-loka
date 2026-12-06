import re
from functools import lru_cache
from aliases import resolve,fold
from knowledge import passages

@lru_cache(maxsize=1)
def index():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    from threadpoolctl import threadpool_limits
    rows=list(passages())
    vec=TfidfVectorizer(stop_words='english',sublinear_tf=True,strip_accents='unicode')
    x=vec.fit_transform(p for _,p in rows)
    model=TruncatedSVD(n_components=96,random_state=42)
    with threadpool_limits(limits=1):
        dense=normalize(model.fit_transform(x))
    return rows,vec,x,model,dense

def search(q,k):
    import numpy as np
    rows,vec,x,model,dense=index()
    terms=[]
    for word in re.findall(r'[^\W\d_]+[\u0900-\u097f]*',q):
        label=resolve(word)
        term=fold(label or word)
        terms.append(term)
        if label: terms.extend([term,term,term+'s'])
    query=vec.transform([' '.join(terms)])
    if not query.nnz: return []
    v=model.transform(query)[0]
    scores=.65*(x@query.T).toarray().ravel()+.35*(dense@v)/max(np.linalg.norm(v),1e-10)
    hits=[]
    for i in scores.argsort()[::-1][:k]:
        if scores[i]<=0: continue
        loc,p=rows[i]
        sentences=re.split(r'(?<=[.?!])\s+',p)
        best=max(sentences,key=lambda s:sum(t in re.findall(r'\w+',s.lower()) for t in terms))
        start=max(0,p.index(best)-180)
        hits.append(dict(source=loc,excerpt=p[start:start+800],score=round(float(scores[i]),5)))
    return hits
