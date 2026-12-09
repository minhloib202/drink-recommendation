import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
class CollaborativeModel:
    def __init__(self,t,ids):
        self.ids=list(ids); self.r=t.pivot_table(index='user',columns='item',values='rating',aggfunc='mean').reindex(columns=self.ids)
        self.pop=self.r.mean().fillna(3)
        # Mean-centered ratings; missing values contribute zero to similarity.
        z=self.r.sub(self.r.mean(axis=1),axis=0).fillna(0)
        self.sim=pd.DataFrame(cosine_similarity(z),index=z.index,columns=z.index)
    def score(self,user):
        if user not in self.r.index: return (self.pop-1)/4
        w=self.sim.loc[user].drop(user).clip(lower=0).nlargest(15)
        r=self.r.loc[w.index]; means=r.mean(axis=1); base=self.r.loc[user].mean()
        den=r.notna().mul(w,axis=0).sum(); num=r.sub(means,axis=0).fillna(0).mul(w,axis=0).sum()
        pred=(base+num/den.replace(0,np.nan)).fillna(self.pop).clip(1,5)
        return (pred-1)/4
