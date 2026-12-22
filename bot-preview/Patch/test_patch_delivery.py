import sqlite3,tempfile,time,unittest,subprocess,sys
from pathlib import Path
import patch_poll_preview as p
from patch_delivery import deliver,CHANNEL,GUILD,NAME
HOOK='123456789012345678'
class Fake:
    hits=0
    guild=GUILD
    channel=CHANNEL
    error=False
    def metadata(self,_):
        return dict(id=HOOK,guild_id=self.guild,channel_id=self.channel,name=NAME,type=1)
    def post_wait(self,_,body):
        self.hits+=1;self.body=body
        if self.error:raise TimeoutError()
        return dict(id='987654321098765432',channel_id=CHANNEL,webhook_id=HOOK,content=body['content'])
class Test(unittest.TestCase):
    def setUp(self):
        self.d=tempfile.TemporaryDirectory();self.path=Path(self.d.name)/'state.sqlite3';self.db=p.connect(self.path)
        self.db.execute("INSERT INTO release_state VALUES (1,'v1','https://github.com/reallabsprojects/RealCreativeX/releases/tag/v1',0,'review')");self.db.commit()
        self.f=Fake()
        self.opt=dict(enabled=True,provider=lambda:f'https://discord.com/api/webhooks/{HOOK}/'+40*'X',transport=self.f,privacy_probe=lambda:dict(guild_id=GUILD,channel_id=CHANNEL,checked_at=time.time(),everyone_view_explicitly_denied=True))
    def tearDown(self):
        self.db.close();self.d.cleanup()
    def test_denies_default_and_wrong_target(self):
        self.assertEqual(deliver(self.db,1,HOOK),'disabled')
        self.f.channel='wrong';self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'wrong-webhook')
        self.f.channel=CHANNEL;self.f.guild='wrong';self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'wrong-webhook')
        self.f.guild=GUILD;self.opt['privacy_probe']=lambda:dict(guild_id=GUILD,channel_id=CHANNEL,checked_at=time.time()-60,everyone_view_explicitly_denied=True)
        self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'not-private');self.assertEqual(self.f.hits,0)
    def test_delivery_once_no_mentions(self):
        self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'delivered')
        self.assertEqual(self.f.body['allowed_mentions'],dict(parse=[],users=[],roles=[],replied_user=False))
        self.db.close();self.db=p.connect(self.path)
        self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'held-delivered')
        self.assertEqual(self.f.hits,1)
    def test_ambiguous_never_replayed_after_restart(self):
        self.f.error=True
        self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'ambiguous')
        self.db.close();self.db=p.connect(self.path);self.f.error=False
        self.assertEqual(deliver(self.db,1,HOOK,**self.opt),'held-ambiguous')
        self.assertEqual(self.f.hits,1)
    def test_cli_default_safe(self):
        out=subprocess.check_output([sys.executable,'patch_supervise.py','--db',str(self.path)],text=True)
        self.assertIn('dry-run-no-network',out);self.assertIn('"send_enabled": false',out)
