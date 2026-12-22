import sqlite3,tempfile,unittest,datetime as dt
from pathlib import Path
import patch_pipeline as q
import patch_poll_preview as p
from test_patch_delivery import Fake,HOOK,CHANNEL,GUILD
class Pipeline(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.path=Path(self.t.name)/'q.sqlite3';self.db=p.connect(self.path)
  self.now=20000000;self.fake=Fake()
  self.opts={'webhook_id':HOOK,'provider':lambda:f'https://discord.com/api/webhooks/{HOOK}/'+40*'X','transport':self.fake,
   'privacy_probe':lambda:dict(guild_id=GUILD,channel_id=CHANNEL,everyone_view_explicitly_denied=True,checked_at=__import__('time').time())}
 def tearDown(self):
  self.db.close();self.t.cleanup()
 def row(self,i,seconds):
  return dict(id=i,tag_name=f'v{i}',html_url=f'https://github.com/reallabsprojects/RealCreativeX/releases/tag/v{i}',published_at=dt.datetime.fromtimestamp(self.now+seconds,dt.timezone.utc).isoformat(),draft=False,prerelease=False)
 def test_baseline_no_send_then_realistic_new_release(self):
  first=q.run_cycle(self.db,fetcher=lambda _ :([self.row(1,-10)],'a',0),now=self.now,explicit_enable=True,approved_release_id=1,adapters=self.opts)
  self.assertEqual((first['poll'],first['candidate_count'],self.fake.hits),('first-run-silent',0,0))
  next_=q.run_cycle(self.db,fetcher=lambda _ :([self.row(1,-10),self.row(2,600)],'b',0),now=self.now+901,explicit_enable=False,approved_release_id=2,adapters=self.opts)
  self.assertEqual((next_['poll'],next_['candidate_count'],self.fake.hits),('checked',1,0))
  pick=q.run_cycle(self.db,now=self.now+902,explicit_enable=True,approved_release_id=2,adapters=self.opts)
  self.assertEqual((pick['delivery'],self.fake.hits),('delivered',1))
  self.db.close();self.db=p.connect(self.path)
  pick=q.run_cycle(self.db,now=self.now+903,explicit_enable=True,approved_release_id=2,adapters=self.opts)
  self.assertEqual((pick['delivery'],self.fake.hits),('held-delivered',1))
 def test_status_omits_external_details(self):
  fact='https://discord.com/api/webhooks/fake-placeholder'
  status=q.redact_event(fact,fact,fact)
  self.assertNotIn(fact,str(status))
 def test_clean_health(self):
  health=Path(self.t.name)/'health.json'
  q.write_health(health,q.redact_event('cached','disabled',1))
  self.assertIn('"delivery": "disabled"', health.read_text())
  self.assertEqual(list(health.parent.glob('*.tmp')),[])
