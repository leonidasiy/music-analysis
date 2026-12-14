"""One-thread CPU policy belongs at the isolated launcher, not in a library call."""
import os,sys,types,unittest
from pathlib import Path
from unittest.mock import Mock,patch
from research import run_private_btc as launch
class LauncherThreadPolicy(unittest.TestCase):
 def test_launcher_configures_future_request_workers(self):
  app=Mock();server=types.ModuleType('server');server.app=app
  with patch.dict(os.environ,{'OMP_NUM_THREADS':'3','MKL_NUM_THREADS':'3'}),patch.dict(sys.modules,{'server':server}),patch.object(launch,'validated_checkpoint',return_value=Path('/fixture/not-loaded.pth')):
   launch.main([])
   self.assertEqual(os.environ['OMP_NUM_THREADS'],'1')
   self.assertEqual(os.environ['MKL_NUM_THREADS'],'1')
   app.run.assert_called_once_with(host='127.0.0.1',port=5017,debug=False,threaded=True)
if __name__=='__main__':unittest.main()
