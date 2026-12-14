"""BTC loader must not mutate unrelated process-wide torch thread settings."""
from pathlib import Path
import hashlib,os,tempfile,unittest
from unittest.mock import Mock,patch
import torch
from research import btc_chord_model as btc
class ThreadPolicy(unittest.TestCase):
 def test_load_keeps_callers_thread_pool(self):
  previous=torch.get_num_threads();torch.set_num_threads(2)
  try:
   with tempfile.TemporaryDirectory() as folder:
    p=Path(folder)/'unit-test-weights';p.write_bytes(b'unit-test-only')
    payload={'idx_to_chord':{i:'N' if i==169 else 'C' for i in range(170)},'normalization':{'mean':[0.],'std':[1.]},'model_state_dict':{'fixture':torch.zeros(1)}}
    with patch.dict(os.environ,{'MUSIC_PRIVATE_CHORD_ACK':btc.ACK_VALUE}),patch.object(btc,'CHECKPOINT_SHA256',hashlib.sha256(p.read_bytes()).hexdigest()),patch('torch.load',return_value=payload) as load,patch('research.btc_vendor.models.btc_model.BTC_model',return_value=Mock()):
     btc.load_backend(p)
    self.assertEqual(torch.get_num_threads(),2)
    self.assertIs(load.call_args.kwargs['weights_only'],True)
  finally:torch.set_num_threads(previous)
if __name__=='__main__':unittest.main()
