def combine(content,collaborative,alpha=.6):
    if not 0<=alpha<=1: raise ValueError('alpha phải nằm trong [0,1]')
    return alpha*content+(1-alpha)*collaborative.reindex(content.index)
