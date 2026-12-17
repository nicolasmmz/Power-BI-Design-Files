import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
def prep(df):
    df=df.copy(); df['DETALLE']=df.DETALLE.fillna('').astype(object).map(str); df['cod']=df.TEMA_cod.fillna(-1).astype(int).astype(str); return df
def model():
    ct=ColumnTransformer([('w',TfidfVectorizer(strip_accents='unicode',ngram_range=(1,2),sublinear_tf=True),'DETALLE'),
     ('c',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),strip_accents='unicode',sublinear_tf=True,min_df=2),'DETALLE'),
     ('k',OneHotEncoder(handle_unknown='ignore'),['cod'])])
    return make_pipeline(ct,LinearSVC(C=1.0))
