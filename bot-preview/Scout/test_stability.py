import datetime as dt, json, subprocess, sys,tempfile, unittest
from pathlib import Path
from scout import TEXT, PENDING, prepare

class ScoutTests(unittest.TestCase):
 def test_untranslated_fallback_labels_each_locale(self):
  rows=[{'full_name':'org/lib','stargazers_count':42,'description':'Sample'}]
  data=prepare(rows,'weekly',{'org/lib':{'fa':55}},dt.date(2026,12,16))
  self.assertEqual(set(data),set(TEXT))
  for lang,v in data.items():
   self.assertFalse(v['ready_for_review'])
   self.assertIn(PENDING[lang],v['messages'][0]['embeds'][0]['description'])
   self.assertEqual(v['ranking_metric'],'observed_total_stars')
 def test_real_cli_fixture_entrypoint(self):
  with tempfile.TemporaryDirectory() as d:
   source=Path(d)/'input.json';out=Path(d)/'out.json'
   source.write_text('[{"full_name":"org/lib","stargazers_count":19}]')
   subprocess.run([sys.executable,'scout.py','monthly','--fixture',str(source),'--out',str(out)],check=True,timeout=5,capture_output=True)
   data=json.loads(out.read_text())
   self.assertEqual(len(data),9);self.assertEqual(data['fa']['created_window_days'],30)
 def test_malformed_row_skips(self):
  rows=[None,{'full_name':'org/lib','stargazers_count':'oops'},{'full_name':'org/ref','stargazers_count':2}]
  data=prepare(rows,'all-time',{},dt.date(2026,12,16))
  self.assertEqual(len(data['en']['messages'][0]['embeds']),1)
