"""Launch the local app with an explicitly acknowledged private chord experiment.
The machine-specific .env.private-chords file is ignored by Git; it is not a
commercial-use permission. The regular server.py launch remains unchanged.
"""
import argparse,json,os,sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

def main():
 root=Path(__file__).resolve().parents[1]
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--port',type=int,default=5017);args=p.parse_args()
 config=json.loads((root/'.env.private-chords').read_text())
 if config.get('ack')!='research-only-noncommercial':raise SystemExit('Private noncommercial acknowledgement required')
 for key in ('provider','python'):
  path=Path(config[key])
  if not path.is_absolute() or not path.is_file():raise SystemExit('Private provider setup is unavailable')
 os.environ.update(MUSIC_PRIVATE_CHORD_HYBRID='1',MUSIC_PRIVATE_CHORD_ACK=config['ack'],MUSIC_PRIVATE_CHORD_PROVIDER=config['provider'],MUSIC_PRIVATE_CHORD_PYTHON=config['python'])
 from server import app
 app.run(host='127.0.0.1',port=args.port,debug=False,threaded=True)
if __name__=='__main__':main()
