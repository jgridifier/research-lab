import pandas as pd, numpy as np, re, json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
BASE='/workspace/q2-mock-zbb/output'
for book in ['Corning_mock','MorganStanley_mock']:
    p=pd.read_csv(f'{BASE}/{book}/programs.csv'); h=pd.read_csv(f'{BASE}/{book}/history.csv')
    Y=h.pivot(index='fiscal_year',columns='program_id',values='actual_usd').fillna(0.0)
    Y=Y.loc[:, Y.sum()>0]
    p=p.set_index('program_id').loc[Y.columns]
    def scrub(t):
        s=re.split(r'(?<=[.!?])\s+', t)
        return ' '.join(x for x in s if not re.search(r'\d', x))
    txt=p['description'].map(scrub)
    tf=TfidfVectorizer(ngram_range=(1,2),min_df=5,stop_words='english',sublinear_tf=True)
    M=tf.fit_transform(txt); svd=TruncatedSVD(10,random_state=20261209); Z=svd.fit_transform(M)
    Z=(Z-Z.mean(0))/Z.std(0)
    terms=np.array(tf.get_feature_names_out())
    top={f'X{j+1}':list(terms[np.argsort(-svd.components_[j])[:8]]) for j in range(10)}
    T=p[['segment','function','stated_cost_type','stated_discretionary','stated_intent','zbb_bucket','region','union_share']].copy()
    T['union_share']=T['union_share'].fillna(0.0)
    for j in range(10): T[f'X{j+1}']=Z[:,j]
    T.index.name='program_id'
    out=f'out/{book}'; import os; os.makedirs(out,exist_ok=True)
    (Y/1e6).to_csv(f'{out}/Y.csv'); T.to_csv(f'{out}/traits.csv')
    E=pd.DataFrame({'year':Y.index.values}); E.to_csv(f'{out}/env.csv',index=False)
    json.dump({'n_programs':int(Y.shape[1]),'years':[int(y) for y in Y.index],'tfidf_terms':int(M.shape[1]),'svd_var_ratio':svd.explained_variance_ratio_.round(4).tolist(),'top_terms':top,'scrubbed_example':txt.iloc[0]},open(f'{out}/prep.json','w'),indent=1)
    print(book, Y.shape, M.shape, svd.explained_variance_ratio_.sum().round(3)); print(top['X1'][:6], top['X2'][:6])
