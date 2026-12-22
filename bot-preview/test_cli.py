import json,sys,subprocess,tempfile,unittest
from pathlib import Path
base=Path(__file__).resolve().parent
class Cli(unittest.TestCase):
 def check(self,mode,cfg):
  with tempfile.TemporaryDirectory() as t:
   path=Path(t)/'test.json';path.write_text(json.dumps(cfg))
   r=subprocess.run([sys.executable,str(base/'bot.py'),mode,'--config',str(path)],capture_output=True,cwd=t)
   self.assertEqual(r.returncode,2)
   self.assertIn(b'Invalid configuration',r.stderr)
   self.assertFalse(list(Path(t).glob('*.sqlite3')))
 def test_placeholders_in_all_modes(self):
  for mode in ('welcome','rank','news','music'):
   with self.subTest(mode=mode):self.check(mode,json.loads((base/'config.example.json').read_text()))
 def test_feed_outside_allowlist(self):
  self.check('news',dict(guild_id=1,news_channel_id=2,allowed_feed_hosts=['example.org'],feeds=['https://bad.example/feed']))
 def test_stats_string_rejected(self):
  self.check('rank',dict(guild_id=1,rank_channel_ids=[2],rank_roles={'5':3,'15':4,'30':5},server_stats_enabled='false'))
if __name__=='__main__':unittest.main(verbosity=2)
