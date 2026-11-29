"""A trained short-window token baseline with explicit hierarchical backoff."""
import collections
import math
from opaque_source import EMISSIONS


class ShortWindowBaseline:
    def __init__(self,strength=5.0):
        if strength<=0:raise ValueError('invalid smoothing strength')
        self.strength=float(strength)
        self.counts=collections.defaultdict(collections.Counter)

    @staticmethod
    def key(probe,history,order):
        return (probe,tuple(tuple(x) for x in history[-order:]) if order else ())

    def add(self,history,probe,actual):
        if actual not in EMISSIONS:raise ValueError('unknown emission')
        for order in (0,1,2):self.counts[self.key(probe,history,order)][actual]+=1

    def predict(self,history,probe):
        # Each order is regularised toward the lower-order distribution. All
        # inputs are observable action/emission tokens, never latent state.
        p={e:1/len(EMISSIONS) for e in EMISSIONS}
        for order in (0,1,2):
            counts=self.counts.get(self.key(probe,history,order),{})
            n=sum(counts.values())
            p={e:(counts.get(e,0)+self.strength*p[e])/(n+self.strength) for e in EMISSIONS}
        return p

    def serialise(self):
        rows=[]
        for (probe,context),counts in sorted(self.counts.items()):
            rows.append({'probe':probe,'context':[list(x) for x in context],
                         'counts':{e:int(counts.get(e,0)) for e in EMISSIONS}})
        return {'strength':self.strength,'rows':rows}

    @classmethod
    def from_json(cls,data):
        x=cls(data['strength'])
        for row in data['rows']:
            key=(row['probe'],tuple(tuple(p) for p in row['context']))
            x.counts[key].update(row['counts'])
        return x
