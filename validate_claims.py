from aliases import resolve
from claims import extract

def validate(row,p):
    if row not in list(extract(p)):
        raise ValueError('Candidate does not match source span and rule')
    # Evidence specificity, not a probability of truth.
    score=1 if row['relation']=='epithet' else 2+int(bool(resolve(row['target'])))
    return dict(**row,support=score,status='needs_review')
