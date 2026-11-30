"""Exercise complete restart and functional memory checks on recorded inputs."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from durable_silent_day import ARMS,bootstrap,measure,source_events
from reader import Reader
from state_checkpoint import canonical,read_checkpoint,restore_reader,snapshot_reader,write_checkpoint

ARCHIVE=Path(os.environ.get('AMELIA_ARCHIVE_DIR','inputs/structured_source/output/archive')).resolve()
ACTIVE=Path(os.environ.get('AMELIA_ACTIVE_DIR','inputs/active_source/active')).resolve()

def child(checkpoint,out):
    # Any hidden source-history replay through the input interface is an error.
    def forbidden(*args,**kwargs):raise AssertionError('source acceptance during cold restore')
    Reader.accept=forbidden
    readers,meta,_=read_checkpoint(checkpoint)
    for reader in readers.values():reader.silent(10)
    write_checkpoint(out,readers,meta)

class CheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readers,cls.metadata=bootstrap(ARCHIVE,ACTIVE,.1)

    def test_actual_source_events_and_matched_ablation(self):
        r=self.readers
        self.assertEqual(source_events(r['active']),24)
        self.assertEqual(source_events(r['archive']),120)
        self.assertEqual(source_events(r['archive_shuffled']),120)
        self.assertEqual(source_events(r['active_memory_erased']),0)
        left=snapshot_reader(r['active']);right=snapshot_reader(r['active_memory_erased'])
        left['memory']=right['memory']
        self.assertEqual(left,right)

    def test_exact_restore_and_no_checkpoint_alias(self):
        for reader in self.readers.values():
            old=snapshot_reader(reader);clone=restore_reader(old)
            self.assertEqual(canonical(snapshot_reader(clone)),canonical(old))
            clone.silent(1)
            self.assertEqual(canonical(snapshot_reader(reader)),canonical(old))

    def test_cold_process_matches_continuation_without_source_replay(self):
        with tempfile.TemporaryDirectory() as t:
            t=Path(t);first=t/'first.json';second=t/'restored.json'
            write_checkpoint(first,self.readers,self.metadata)
            subprocess.run([sys.executable,str(Path(__file__).resolve()),'--child',str(first),str(second)],
                           check=True,cwd=t,timeout=40)
            restored,meta,_=read_checkpoint(second)
            for name in ARMS:
                continuous=restore_reader(snapshot_reader(self.readers[name]));continuous.silent(10)
                self.assertEqual(canonical(snapshot_reader(continuous)),canonical(snapshot_reader(restored[name])))
            self.assertEqual(meta,self.metadata)
            self.assertEqual(source_events(restored['active']),24)

    def test_pending_event_survives_cold_restore(self):
        reader=restore_reader(snapshot_reader(self.readers['active']))
        reader.process.queue.append({'eventId':'checkpoint-queued-test','sourceDigest':'0'*64,
                                     'attentionVector':[.1]*10})
        clone=restore_reader(snapshot_reader(reader))
        self.assertEqual(reader.process.queue,clone.process.queue)
        self.assertEqual(reader.silent(1),clone.silent(1))
        self.assertEqual(canonical(snapshot_reader(reader)),canonical(snapshot_reader(clone)))

    def test_corruption_is_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'state.json';write_checkpoint(p,self.readers,self.metadata)
            x=json.loads(p.read_text());x['payload']['readers']['active']['process']['current_zone']=99
            p.write_text(json.dumps(x))
            with self.assertRaisesRegex(ValueError,'digest mismatch'):read_checkpoint(p)

    def test_memory_probe_has_no_live_side_effects(self):
        before={k:canonical(snapshot_reader(v)) for k,v in self.readers.items()}
        x=measure(self.readers,self.metadata['probe_vectors'])
        self.assertEqual(x['same_state_probe_count'],8)
        self.assertTrue(any((p['max_common_gate_score_delta'] or 0)>0 for p in x['probes']))
        self.assertEqual(before,{k:canonical(snapshot_reader(v)) for k,v in self.readers.items()})

if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[1]=='--child':child(sys.argv[2],sys.argv[3])
    else:unittest.main()
