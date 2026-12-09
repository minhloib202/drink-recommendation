import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
MOODS={'Bình thường':(None,None),'Mệt mỏi':(None,100),'Thư giãn':(2,0),'Căng thẳng':(2,0),'Vui vẻ':(4,None),'Muốn giải khát':(2,30)}
class ContentModel:
    def __init__(self,d):
        self.d=d.reset_index(drop=True); self.ids=self.d.item.tolist()
        self.categories=sorted(d.category.unique()); self.periods=sorted(d.period.unique())
        self.cols=['sweet','caffeine','calories','price']; self.scale=np.maximum(d[self.cols].max().to_numpy(float),1)
        self.text=TfidfVectorizer().fit_transform(d.flavor).toarray()
        self.x=self.encode(self.d[self.cols].to_numpy(float),self.d.category,self.d.period,self.text)
    def encode(self,nums,cats,periods,txt):
        a=np.clip(nums/self.scale,0,1)
        return np.column_stack([a,1-a,np.array([[c==v for v in self.categories] for c in cats],float),np.array([[p==v for v in self.periods] for p in periods],float)*.5,txt*.5])
    def score(self,profile,history=None,mood='Bình thường',category=None,calories=None,flavor=None):
        p=profile; s,c=MOODS[mood]; sweet=p['sweet'] if s is None else .7*p['sweet']+.3*s; caf=p['caffeine'] if c is None else .7*p['caffeine']+.3*c
        cat=category or ''; cal=calories if calories is not None else self.d.calories.median()
        txt=self.text[self.ids.index(flavor)] if flavor in self.ids else np.zeros(self.text.shape[1])
        q=self.encode(np.array([[sweet,caf,cal,p['budget']]]),[cat],[p['period']],txt[None,:])
        # Unspecified categorical/text blocks do not influence similarity.
        x=self.x.copy(); start=8
        if not category: x[:,start:start+len(self.categories)]=0
        if flavor not in self.ids: x[:,-self.text.shape[1]:]=0
        scores=cosine_similarity(q,x)[0]
        if history is not None:
            h=history[history.rating>=4].groupby('item').rating.mean(); idx=[self.ids.index(i) for i in h.index if i in self.ids]
            if idx: scores=.75*scores+.25*cosine_similarity(self.x[idx].mean(axis=0,keepdims=True),self.x)[0]
        return pd.Series(scores,index=self.ids)
