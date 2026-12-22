import asyncio, os, tempfile, sys, types, unittest
import bot
S=types.SimpleNamespace
class Member:
 def __init__(self,g,roles=(),pending=False):
  self.id=1;self.guild=g; self.roles=roles;self.pending=pending;self.bot=False;self.grants=[]
 async def add_roles(self,role,**kw):self.grants.append(role)
class Role:
 def __init__(self,i,perms=0):self.id=i;self.permissions=S(value=perms);self.managed=False
 def is_default(self):return self.id==0
 def __lt__(self,other):return self.id<other.id
class Client:
 current=None
 def __init__(self,**kw):self.events={};self.commands={};Client.current=self
 def event(self,f): self.events[f.__name__]=f;return f
 def run(self,*a,**kw):pass
 def get_guild(self,i):return self.guild
class Tree:
 def __init__(self,b):self.b=b
 def command(self,name,**kw):
  def deco(f):self.b.commands[name]=f;return f
  return deco
 async def sync(self,**kw):pass
class Loop:
 current=None
 def __init__(self,f):self.callback=f;Loop.current=self
 def is_running(self):return False
 def start(self):pass
class Channel:
 def __init__(self,i):self.id=i;self.out=[]
 async def send(self,x):self.out.append(x)
 def permissions_for(self,*args):return S(view_channel=False)
class Res:
 async def send_message(self,x,**kw): self.message=x
 async def defer(self,**kw):pass
 async def send(self,x,**kw): self.message=x
roles={k:Role(k) for k in [1,2,5,15,30,50]}
disc=S(Object=lambda **k:S(**k), Intents=lambda **k:S(**k), AllowedMentions=S(none=lambda:None), Client=Client, TextChannel=Channel, Member=Member, MessageType=S(default=0,reply=1), Interaction=object, app_commands=S(CommandTree=Tree), FFmpegPCMAudio=lambda s:s,ClientException=RuntimeError,HTTPException=IOError,utils=S(escape_markdown=lambda x:x))
ext=S(tasks=S(loop=lambda **k:Loop))
sys.modules['discord']=disc;sys.modules['discord.ext']=ext
original_connect=bot.sqlite3.connect
connections=[]
class DeferredClose:
 def __init__(self,*args):
  self.inner=original_connect(*args);connections.append(self.inner)
 def __getattr__(self,name):return getattr(self.inner,name)
 def close(self):pass
bot.sqlite3.connect=DeferredClose
def start(mode,**kw):
 os.environ['REALLABS_'+mode.upper()+'_TOKEN']='mock-only'
 bot.run(mode,dict(guild_id=123,**kw));return Client.current
class Runtime(unittest.IsolatedAsyncioTestCase):
 def setUp(self):
  self.old=os.getcwd();self.work=tempfile.TemporaryDirectory();os.chdir(self.work.name)
  self.dest=Channel(10)
  self.guild=S(id=123,get_channel=lambda i:self.dest if i==10 else None,get_role=roles.get,me=S(top_role=roles[50]),channels=[],default_role=Role(0))
 def tearDown(self):
  for c in connections:c.close()
  connections.clear()
  os.chdir(self.old);self.work.cleanup()
 async def test_welcome_pending_and_resubscribe(self):
  b=start('welcome',language_roles={'FA':1,'EN':2},welcome_channels={'FA':10,'EN':10})
  callback=b.events['on_member_update']; g=self.guild
  await callback(Member(g,[]),Member(g,[roles[1]],pending=True))
  self.assertFalse(self.dest.out)
  await callback(Member(g,[roles[1]],pending=True),Member(g,[roles[1]]))
  await callback(Member(g,[]),Member(g,[roles[2]]))
  self.assertEqual(self.dest.out,[bot.HELLO['FA']])
 async def test_rank_filters_reject_privileged_and_recover(self):
  b=start('rank',rank_channel_ids=[10],rank_roles={'5':5})
  call=b.events['on_message']; m=Member(self.guild); g=self.guild
  msg=S(id=1,guild=g,author=m,webhook_id=None,channel=self.dest,type=0)
  clock=bot.time.time
  try:
   for i in range(19):
    msg.id=i+1
    bot.time.time=lambda:2000+61*i
    await call(msg)
   bot.time.time=lambda:4000
   msg.type=4;await call(msg);self.assertFalse(m.grants)
   msg.type=0;msg.id=20
   g.channels=[S(overwrites={roles[5]:object()})];await call(msg);self.assertFalse(m.grants)
   bot.time.time=lambda:4100;msg.id=21;g.channels=[];await call(msg);self.assertEqual(m.grants,[roles[5]])
  finally:bot.time.time=clock
 async def test_stats_disabled_and_aggregate_only(self):
  options=dict(rank_channel_ids=[],rank_roles={})
  self.assertNotIn('serverstats',start('rank',**options).commands)
  b=start('rank',server_stats_enabled=True,**options)
  self.guild.member_count=600;self.guild.roles=[Role(0),Role(1)];self.guild.channels=[object(),object()]
  i=S(guild=self.guild,response=Res());await b.commands['serverstats'](i)
  self.assertEqual(i.response.message,'Members (Discord count): 600 | Channels (cached): 2 | Roles (cached): 1')
  i.guild=S(id=999);await b.commands['serverstats'](i);self.assertIn('Unavailable',i.response.message)
 async def test_news_suppresses_baseline_and_repeat(self):
  old=bot.fetch
  try:
   first=[('old','https://example.org/old')]
   rows=list(first);bot.fetch=lambda *a:list(rows)
   b=start('news',news_channel_id=10,feeds=['https://example.org/feed'],allowed_feed_hosts=['example.org']);b.guild=self.guild
   await Loop.current.callback();self.assertFalse(self.dest.out)
   rows.append(('new','https://example.org/new'))
   await Loop.current.callback();await Loop.current.callback()
   self.assertEqual(self.dest.out,['new\n<https://example.org/new>'])
  finally:bot.fetch=old
 async def test_voice_channel_guard_and_start_stop(self):
  from pathlib import Path
  Path('test.wav').touch()
  b=start('music',music_dir='.',music_command_channel_id=10,music_voice_channel_id=99)
  vc=S(playing=False,channel=None,is_playing=lambda:vc.playing)
  voice=S(id=99)
  async def connect():self.guild.voice_client=vc;vc.channel=voice;return vc
  voice.connect=connect
  def play(source,after):vc.playing=True;vc.source=source
  async def disconnect():vc.playing=False;self.guild.voice_client=None
  vc.play=play;vc.disconnect=disconnect
  self.guild.voice_client=None; m=Member(self.guild); m.voice=S(channel=voice)
  i=S(guild=self.guild,user=m,channel_id=44,response=Res(),followup=Res())
  await b.commands['labplay'](i,'test.wav');self.assertIsNone(self.guild.voice_client)
  i.channel_id=10;await b.commands['labplay'](i,'../test.wav');self.assertFalse(vc.playing)
  await b.commands['labplay'](i,'test.wav');self.assertTrue(vc.playing)
  await b.commands['labplay'](i,'test.wav');self.assertEqual(i.followup.message,'Voice is busy.')
  await b.commands['labstop'](i);self.assertIsNone(self.guild.voice_client)
if __name__=='__main__':unittest.main(verbosity=2)
