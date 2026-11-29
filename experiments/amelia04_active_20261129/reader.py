"""0.4 governed process plus explicit, non-canonical Theta=12 release."""
import copy
import hashlib
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
sys.path.insert(0,str(HERE.parent/'amelia04_ingression_20261129'))
from receiver import EncounterProcess
from subdecadence import card_attention
from acoustic_bridge import PAIRS, reading


def field(values):
    out=[0.0]*10
    for (lo,hi),v in zip(PAIRS,values):
        out[lo]=(1-float(v))/5
        out[hi]=float(v)/5
    return out


class Reader:
    def __init__(self,enable_release=True):
        self.process=EncounterProcess(current_zone=7)
        self.enable_release=bool(enable_release)
        self.warp_run=0
        self.previous=None
        self.last_nonwarp_target=None
        self.transitions=[]

    def _one(self,zone,offer):
        process=self.process
        released=False
        # This added one-use flight is explicit. It is not an existing edge of
        # the canonical 29-gate graph, nor a source-caused spontaneous exit.
        saved=[]
        gate=None
        if self.enable_release and process.current_zone in (3,6) and self.warp_run>=12 and self.last_nonwarp_target is not None:
            for g in process.gates:
                if int(g['source'])==process.current_zone:
                    saved.append((g,g['isOpen']));g['isOpen']=False
            gate={'id':'experimental-theta12-flight','source':process.current_zone,
                  'target':self.last_nonwarp_target,'label':'Theta 12 experimental release',
                  'flux':.94,'permeability':.9,'isOpen':True,'resistance':.08}
            process.gates.append(gate)
            released=True
        try: t=process.step(input_zone=zone,encounter=offer)
        finally:
            if gate is not None: process.gates.remove(gate)
            for g,opened in saved: g['isOpen']=opened
        self.warp_run = self.warp_run+1 if t['to_zone'] in (3,6) else 0
        row={'from_zone':t['from_zone'],'to_zone':t['to_zone'],'gate':t['selected_gate_id'],
             'experimental_release':released,'decisions':t['decisions'],'queue_length':t['queue_length']}
        self.transitions.append(row)
        return row

    def accept(self,values,index,with_subdecadence=True):
        values=[float(x) for x in values]
        f=field(values)
        nonwarp=[z for z in range(10) if z not in (3,6)]
        self.last_nonwarp_target=max(nonwarp,key=lambda z:(f[z],-z))
        r=reading(values,self.previous)
        self.previous=values
        if with_subdecadence:
            c=card_attention(r)
            entity=r['terminal_entity']
            if entity:
                poles=[0.0]*10
                for z in entity['zones']: poles[z]+=.5
                vec=[.5*f[z]+.3*c[z]+.2*poles[z] for z in range(10)]
            else: vec=[.6*f[z]+.4*c[z] for z in range(10)]
        else: vec=f
        payload=json.dumps(values,separators=(',',':')).encode()
        offer={'eventId':'source-%06d'%index,'sourceDigest':hashlib.sha256(payload).hexdigest(),
               'attentionVector':vec}
        zone=max(range(10),key=lambda z:(f[z],-z))
        attempts=[]
        first=self._one(zone,offer);attempts.append(first)
        decision=[d for d in first['decisions'] if d['eventId']==offer['eventId']]
        if len(decision)!=1: raise ValueError('missing offer decision')
        while not decision[0]['applied']:
            if decision[0]['disposition']!='DEFER' or len(attempts)>40:
                raise ValueError('source event could not be admitted')
            self.process.memory.consolidate_strain()
            rstep=self._one(zone,None);attempts.append(rstep)
            decision=[d for d in rstep['decisions'] if d['eventId']==offer['eventId']]
            if len(decision)!=1: raise ValueError('queued event lost')
        return {'reading':r,'source_field':f,'attention':vec,'steps':attempts,
                'from_zone':attempts[-1]['from_zone'],'to_zone':attempts[-1]['to_zone'],
                'zone_before_offer':attempts[0]['from_zone'],
                'release_used':any(x['experimental_release'] for x in attempts)}

    def silent(self,count):
        return [self._one(None,None) for _ in range(count)]

    def snapshot(self):
        p=self.process
        m=p.memory.read_memory_bias()
        return {'zone':p.current_zone,'step_count':p.step_count,'warp_run':self.warp_run,
                'memory_bias':m.bias_vector,'hysteresis':m.hysteresis_tension,
                'activations':[round(float(p.zones[i]['activation']),8) for i in range(10)]}
