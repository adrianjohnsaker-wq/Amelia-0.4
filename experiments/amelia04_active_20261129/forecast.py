"""Online, pre-response forecasts from the same acoustic history and pulse."""
import numpy as np


class Forecast:
    def __init__(self):
        self.raw_history=[]
        self.x_base=[]
        self.x_full=[]
        self.y=[]

    def features(self,pulse_meta,state):
        h=self.raw_history[-3:]
        h=[[0.0]*5]*(3-len(h))+h
        base=[1.0,pulse_meta['start_hz']/3000,pulse_meta['end_hz']/3000]
        base += [v for item in h for v in item]
        zone=[float(i==state['zone']) for i in range(10)]
        full=base+state['memory_bias']+state['activations']+zone
        return np.array(base),np.array(full)

    @staticmethod
    def _ridge(xs,ys,x):
        matrix=np.asarray(xs,dtype=float);target=np.asarray(ys,dtype=float)
        # Identical regularization, target and history for both readers.
        weights=np.linalg.solve(matrix.T@matrix + .25*np.eye(matrix.shape[1]),matrix.T@target)
        return float(np.clip(x@weights,0,1)*16000)

    def predict(self,pulse_meta,state):
        b,f=self.features(pulse_meta,state)
        if len(self.y)<4:
            return {'base_hz':None,'full_hz':None,'previous_hz':None if not self.y else self.y[-1]*16000},(b,f)
        return {'base_hz':self._ridge(self.x_base,self.y,b),'full_hz':self._ridge(self.x_full,self.y,f),
                'previous_hz':self.y[-1]*16000},(b,f)

    def update(self,x,feature):
        b,f=x
        self.x_base.append(b);self.x_full.append(f)
        self.y.append(float(feature['centroid_hz'])/16000)
        self.raw_history.append(list(feature['normalised']))
