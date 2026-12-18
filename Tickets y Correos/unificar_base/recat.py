import sys; sys.path.insert(0,'/tmp/gen')
from kw import match, TEMA
from kw2 import deriv, supp, DERIV
import pandas as pd
def recat(t):
    t='' if pd.isna(t) else str(t)
    c,k=match(t)
    if c: return TEMA[c],'Palabra clave (parámetros usuario)',k
    k=deriv(t)
    if k: return DERIV,'Derivación a otra área',k
    te,k=supp(t)
    if te: return te,'Palabra clave complementaria',k
    return None,None,None
