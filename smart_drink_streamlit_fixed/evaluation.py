import numpy as np
import pandas as pd
from recommender import ContentModel
from collaborative import CollaborativeModel
from hybrid import combine

def metrics(ranked,relevant,k):
    hits=np.array([i in relevant for i in ranked[:k]],float); dcg=(hits/np.log2(np.arange(len(hits))+2)).sum(); ideal=(1/np.log2(np.arange(min(k,len(relevant)))+2)).sum()
    return [hits.sum()/k,hits.sum()/len(relevant),dcg/ideal if ideal else 0]
def evaluate(d,u,t,k=5,alpha=.6):
    t=t.sort_values('time'); cutoff=t.iloc[int(len(t)*.8)].time; train=t[t.time<cutoff]; test=t[t.time>=cutoff]
    cb=ContentModel(d); cf=CollaborativeModel(train,d.item); rows=[]; n=0
    for _,p in u.iterrows():
        h=train[train.user==p.user]; future=test[test.user==p.user]; relevant=set(future.loc[future.rating>=4,'item'])
        if not relevant: continue
        n+=1; a=cb.score(p,h); b=cf.score(p.user)
        for name,s in [('Content-Based',a),('Collaborative',b),('Hybrid',combine(a,b,alpha)),('Popularity',(cf.pop-1)/4)]:
            rows.append([name,*metrics(s.sort_values(ascending=False).index.tolist(),relevant,k)])
    result=pd.DataFrame(rows,columns=['Mô hình','Precision@K','Recall@K','NDCG@K']).groupby('Mô hình',as_index=False).mean()
    return result,{'train':len(train),'test':len(test),'users':n,'cutoff':str(cutoff)}
