import argparse, asyncio, json, os, re, sqlite3, time
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from xml.etree import ElementTree as ET

NAMES={'welcome':'Orbit RealLabs','rank':'Pulse RealLabs','news':'Signal RealLabs','music':'Tempo RealLabs'}
HELLO=dict(zip('FA EN RU TR AR ZH KO FR DE'.split(),[
'به ریل لبز خوش آمدی! در بخش معرفی بگو چه کار می‌کنی و دوست داری چه چیزی بسازی.',
'Welcome to Real Labs! Introduce yourself and tell us what you’d like to build.',
'Добро пожаловать в Real Labs! Расскажите о себе и о том, что хотите создать.',
'Real Labs’e hoş geldin! Kendini tanıt ve ne yapmak istediğini paylaş.',
'أهلًا بك في Real Labs! عرّف بنفسك وأخبرنا بما تودّ صنعه.',
'欢迎来到 Real Labs！请介绍自己，并说说你想做什么。',
'Real Labs에 오신 것을 환영합니다! 자기소개와 만들고 싶은 것을 알려 주세요.',
'Bienvenue chez Real Labs ! Présente-toi et dis-nous ce que tu aimerais créer.',
'Willkommen bei Real Labs! Stell dich vor und erzähle uns, was du gern bauen möchtest.']))
LEVELS={5:20,15:100,30:250}

def init_rank_state(db):
 if 'last_message' not in {row[1] for row in db.execute('PRAGMA table_info(ranks)')}:
  db.execute('ALTER TABLE ranks ADD COLUMN last_message INTEGER NOT NULL DEFAULT 0')
 db.commit()

def xp(db,uid,now,message_id=None):
 old=db.execute('SELECT xp,last,last_message FROM ranks WHERE uid=?',(uid,)).fetchone()
 if old and (now-old[1]<60 or (message_id is not None and message_id<=old[2])):return None
 score=(old[0] if old else 0)+1
 db.execute('INSERT OR REPLACE INTO ranks(uid,xp,last,last_message) VALUES(?,?,?,?)',(uid,score,now,message_id if message_id is not None else (old[2] if old else 0)));db.commit()
 return score,next((lvl for lvl,minimum in LEVELS.items() if score==minimum),None)

def read_feed(data):
 if re.search(br'<!\s*(DOCTYPE|ENTITY)',data,re.I):raise ValueError('DTD and entity declarations not permitted')
 root=ET.fromstring(data)
 out=[]
 for e in root.findall('./channel/item')+root.findall('{*}entry'):
  t=e.findtext('{*}title','').strip()[:220]
  links=e.findall('{*}link')
  url=next((x.get('href') or (x.text or '').strip() for x in links if x.get('rel','alternate')=='alternate'),'')
  p=urlsplit(url)
  if t and p.scheme=='https' and p.hostname and not p.username and re.fullmatch(r'[^\s<>]+',url) and len(url)<900:out.append((t,url))
 return out

class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs): return None

def fetch(url,hosts):
 p=urlsplit(url)
 if p.scheme!='https' or p.hostname not in hosts or p.username or p.port not in (443,None):raise ValueError('Feed not allowlisted')
 with build_opener(NoRedirect()).open(Request(url,headers={'User-Agent':'RealLabsFeeds/0.1'}),timeout=10) as r:
  data=r.read(1_048_577)
 if len(data)>1_048_576:raise ValueError('Feed too large')
 return read_feed(data)

def feed_key(url):
 # Identity only; keep functional parameters and preserve the original display URL.
 p=urlsplit(url)
 query=urlencode([(k,v) for k,v in parse_qsl(p.query,keep_blank_values=True) if not k.lower().startswith('utm_')])
 return urlunsplit((p.scheme.lower(),p.netloc.lower(),p.path,query,''))

def init_feed_state(db):
 db.execute('CREATE TABLE IF NOT EXISTS delivered_links(key TEXT PRIMARY KEY)')
 # Previously sent/baselined URLs are also considered seen after upgrade.
 db.executemany('INSERT OR IGNORE INTO delivered_links VALUES(?)',[(feed_key(row[0]),) for row in db.execute('SELECT DISTINCT url FROM seen')])
 db.commit()

async def news_cycle(db,dest,feeds,hosts,send_title,fetcher,limit=5):
 sent=0
 if dest is None:return sent
 # Let already-running feeds use the budget before seeding newly configured feeds.
 feeds=sorted(feeds,key=lambda f:db.execute('SELECT 1 FROM baseline WHERE feed=?',(f,)).fetchone() is None)
 for feed in feeds:
  has_baseline=bool(db.execute('SELECT 1 FROM baseline WHERE feed=?',(feed,)).fetchone())
  if has_baseline and sent>=limit:continue
  try:rows=await asyncio.to_thread(fetcher,feed,hosts)
  except (OSError,ValueError,ET.ParseError,UnicodeError) as err:
   print('Feed unavailable:',type(err).__name__);continue
  for title,url in reversed(rows[:25]):
   key=feed_key(url)
   if db.execute('SELECT 1 FROM seen WHERE feed=? AND url=?',(feed,url)).fetchone():continue
   duplicate=db.execute('SELECT 1 FROM delivered_links WHERE key=?',(key,)).fetchone()
   if has_baseline and not duplicate:
    if sent>=limit:break
    if not await send_title(dest,title,url):break
    sent+=1
   db.execute('INSERT OR IGNORE INTO delivered_links VALUES(?)',(key,))
   db.execute('INSERT OR IGNORE INTO seen VALUES(?,?)',(feed,url));db.commit()
  if rows and not has_baseline:
   db.execute('INSERT OR IGNORE INTO baseline VALUES(?)',(feed,));db.commit()
 return sent

def track(root,name):
 if not re.fullmatch(r'[A-Za-z0-9 _-]{1,60}\.(mp3|wav|ogg|opus)',name,re.I):raise ValueError('Unsupported track name')
 p=(root/name).resolve()
 if p.parent!=root or not p.is_file():raise ValueError('Track unavailable')
 return p

def run(mode,cfg):
 import discord
 from discord.ext import tasks
 guildid=int(cfg['guild_id']); guild=discord.Object(id=guildid)
 token=os.environ.get('REALLABS_'+mode.upper()+'_TOKEN')
 if not token:raise SystemExit('Set the token in the environment. Never paste it in chat.')
 intents=discord.Intents(guilds=True,members=mode in ('welcome','rank'),guild_messages=mode=='rank',voice_states=mode=='music')
 bot=discord.Client(intents=intents,allowed_mentions=discord.AllowedMentions.none())
 db=sqlite3.connect('state-'+mode+'.sqlite3')
 db.executescript('CREATE TABLE IF NOT EXISTS ranks(uid INTEGER PRIMARY KEY,xp INTEGER,last INTEGER); CREATE TABLE IF NOT EXISTS welcomed(uid INTEGER PRIMARY KEY); CREATE TABLE IF NOT EXISTS seen(feed TEXT,url TEXT,PRIMARY KEY(feed,url)); CREATE TABLE IF NOT EXISTS baseline(feed TEXT PRIMARY KEY);')
 def in_guild(obj):return obj.guild is not None and obj.guild.id==guildid
 init_rank_state(db)
 if mode=='welcome':
  greeting_lock=asyncio.Lock()
  card_enabled=cfg.get('welcome_card_enabled',False) is True
  public_config=cfg.get('welcome_public_channel_id')
  if card_enabled:
   from orbit_card import make_card
   db.execute('CREATE TABLE IF NOT EXISTS welcome_card_claim (uid INTEGER PRIMARY KEY)');db.commit()
  languages={int(i):code for code,i in cfg['language_roles'].items()}
  pending_jobs={}
  def choices(member):
   return {languages[r.id] for r in member.roles if r.id in languages}
  async def greet(member,lang):
   dest=member.guild.get_channel(public_config or int(cfg['welcome_channels'][lang]))
   if not dest:return
   async with greeting_lock:
    if db.execute('SELECT 1 FROM welcomed WHERE uid=?',(member.id,)).fetchone():return
    delivery={}
    if card_enabled:
     if db.execute('SELECT 1 FROM welcome_card_claim WHERE uid=?',(member.id,)).fetchone():return
     try:
      asset=getattr(member,'display_avatar',None)
      png=await asyncio.wait_for(asyncio.to_thread(make_card,lang,getattr(member,'display_name',''),getattr(asset,'url',''),member.id,guildid),5)
      delivery={'file':discord.File(png,filename='orbit-welcome.png',description=HELLO[lang]),
                'allowed_mentions':discord.AllowedMentions.none()}
     except Exception: pass # Keep the same locale on plain-text fallback.
     db.execute('INSERT OR IGNORE INTO welcome_card_claim VALUES (?)',(member.id,));db.commit()
    try:await dest.send(HELLO[lang],**delivery)
    except discord.HTTPException:
     if card_enabled:print('Orbit: check private destination before manually retrying uncertain welcome.')
     else:print('Orbit: welcome delivery not recorded; will retry on a subsequent eligible update.')
     return
    db.execute('INSERT OR IGNORE INTO welcomed VALUES(?)',(member.id,))
    if card_enabled:db.execute('DELETE FROM welcome_card_claim WHERE uid=?',(member.id,))
    db.commit()
  async def after_grace(guild,uid):
   try:
    await asyncio.sleep(cfg.get('welcome_language_grace_seconds',90))
    try:member=await asyncio.wait_for(guild.fetch_member(uid),5)
    except (discord.HTTPException,asyncio.TimeoutError):return
    if not member.bot and not member.pending:
     selected=choices(member)
     await greet(member,next(iter(selected)) if len(selected)==1 else 'EN')
   finally:pending_jobs.pop(uid,None)
  def wait_language(member):
   uid=member.id
   if uid not in pending_jobs and len(pending_jobs)<128 and not db.execute('SELECT 1 FROM welcomed WHERE uid=?',(uid,)).fetchone():
    pending_jobs[uid]=asyncio.create_task(after_grace(member.guild,uid))
  async def process(member):
   if not in_guild(member) or member.bot or member.pending:return
   selected=choices(member)
   if len(selected)==1:
    await greet(member,next(iter(selected)))
   elif public_config:wait_language(member)
  if public_config:
   @bot.event
   async def on_member_join(member):
    await process(member)
  @bot.event
  async def on_member_update(before,after):
   # Public mode never sweeps an existing member on arbitrary profile changes.
   if public_config and not (before.pending and not after.pending or choices(before)!=choices(after)):
    return
   await process(after)
 if mode=='rank':
  rank_tree=discord.app_commands.CommandTree(bot)
  if cfg.get('server_stats_enabled',False):
   @rank_tree.command(name='serverstats',description='Show aggregate server stats privately',guild=guild)
   async def stats(i:discord.Interaction):
    if not in_guild(i):return await i.response.send_message('Unavailable outside Real Labs.',ephemeral=True)
    stats_channels=cfg.get('server_stats_channel_ids')
    if stats_channels is not None and i.channel_id not in stats_channels:
     return await i.response.send_message('Server stats are not enabled in this channel.',ephemeral=True)
    if getattr(getattr(i,'user',None),'pending',False):
     return await i.response.send_message('Complete server onboarding first.',ephemeral=True)
    g=i.guild
    total=str(g.member_count) if g.member_count is not None else 'unknown'
    await i.response.send_message(f'Members (Discord count): {total} | Channels (cached): {len(g.channels)} | Roles (cached): {sum(not r.is_default() for r in g.roles)}',ephemeral=True)
  widget_config=cfg.get('pulse_widget')
  if widget_config:
   from pulse_widget import Widget
   widget=Widget(db,guildid,widget_config,discord)
   @tasks.loop(minutes=20)
   async def pulse_widget_loop():
    state=await widget.tick(bot)
    if state!=getattr(bot,'pulse_widget_state',None):
     print('Pulse widget:',state);bot.pulse_widget_state=state
  @bot.event
  async def on_ready():
   if widget_config and not pulse_widget_loop.is_running():pulse_widget_loop.start()
   if not getattr(bot,'stats_synced',False):
    await rank_tree.sync(guild=guild);bot.stats_synced=True
  @bot.event
  async def on_message(m):
   if not in_guild(m) or m.author.bot or m.webhook_id or m.channel.id not in cfg['rank_channel_ids']:return
   if not isinstance(m.author,discord.Member) or m.author.pending or m.type not in (discord.MessageType.default,discord.MessageType.reply):return
   result=xp(db,m.author.id,int(time.time()),m.id)
   if not result:return
   reached=[level for level,minimum in LEVELS.items() if result[0]>=minimum]
   if not reached:return
   rid=cfg['rank_roles'].get(str(max(reached)))
   role=m.guild.get_role(int(rid)) if rid else None
   if role and role.permissions.value==0 and not role.managed and role not in m.author.roles and role<m.guild.me.top_role:
    if all(role not in c.overwrites for c in m.guild.channels):
     try:await m.author.add_roles(role,reason='Cosmetic Real Labs participation rank')
     except discord.HTTPException:
      print('Pulse: role grant unavailable; will retry on a subsequent eligible message.')
 if mode=='news':
  init_feed_state(db)
  async def send_title(dest,title,url):
   try:
    await dest.send(discord.utils.escape_markdown(title)+'\n<'+url+'>')
    return True
   except discord.HTTPException:return False
  @tasks.loop(minutes=20)
  async def poll():
   server=bot.get_guild(guildid)
   dest=server.get_channel(int(cfg['news_channel_id'])) if server else None
   if cfg.get('news_private_only',True):
    if not dest or not isinstance(dest,discord.TextChannel) or dest.permissions_for(server.default_role).view_channel:return
   await news_cycle(db,dest,cfg['feeds'],set(cfg['allowed_feed_hosts']),send_title,fetch,limit=5)
  @bot.event
  async def on_ready():
   if not poll.is_running():poll.start()
 if mode=='music':
  tree=discord.app_commands.CommandTree(bot)
  root=Path(cfg.get('music_dir','music')).resolve()
  voice_lock=asyncio.Lock()
  generation=0
  async def expire(vc,expected):
   await asyncio.sleep(45)
   async with voice_lock:
    if generation==expected and vc.is_connected() and not vc.is_playing():
     try:await vc.disconnect()
     except (discord.HTTPException,discord.ClientException,OSError,asyncio.TimeoutError):
      print('Tempo: idle disconnect unavailable.')
  async def allowed(i):
   return in_guild(i) and i.channel_id==int(cfg['music_command_channel_id']) and isinstance(i.user,discord.Member) and i.user.voice and i.user.voice.channel.id==int(cfg['music_voice_channel_id'])
  @tree.command(name='labplay',description='Play an operator-approved local audio file',guild=guild)
  async def play(i:discord.Interaction,filename:str):
   nonlocal generation
   if not await allowed(i):return await i.response.send_message('Use the configured music text and voice channels.',ephemeral=True)
   try:p=track(root,filename)
   except ValueError:return await i.response.send_message('Approved track not found.',ephemeral=True)
   await i.response.defer(ephemeral=True)
   try:
    async with voice_lock:
     vc=i.guild.voice_client or await i.user.voice.channel.connect()
     if vc.channel.id!=i.user.voice.channel.id or vc.is_playing():return await i.followup.send('Voice is busy.',ephemeral=True)
     generation+=1
     expected=generation
     loop=asyncio.get_running_loop()
     def finished(err):
      if err:print('Audio ended with an error:',type(err).__name__)
      loop.call_soon_threadsafe(lambda:asyncio.create_task(expire(vc,expected)))
     player=None
     try:
      player=discord.FFmpegPCMAudio(str(p))
      vc.play(player,after=finished)
     except Exception:
      if player is not None:player.cleanup()
      asyncio.create_task(expire(vc,expected))
      raise
   except (discord.ClientException,OSError,asyncio.TimeoutError):
    return await i.followup.send('Voice unavailable. Check Connect/Speak, Opus and FFmpeg.',ephemeral=True)
   await i.followup.send('Playing approved audio.',ephemeral=True)
  @tree.command(name='labstop',description='Disconnect Tempo RealLabs',guild=guild)
  async def stop(i:discord.Interaction):
   nonlocal generation
   if not await allowed(i):return await i.response.send_message('Join the configured voice channel first.',ephemeral=True)
   await i.response.defer(ephemeral=True)
   try:
    async with voice_lock:
     vc=i.guild.voice_client
     if vc and vc.channel.id==int(cfg['music_voice_channel_id']):
      await vc.disconnect()
      generation+=1
   except (discord.HTTPException,discord.ClientException,OSError,asyncio.TimeoutError):
    return await i.followup.send('Voice disconnect failed. Check bot permissions.',ephemeral=True)
   await i.followup.send('Stopped.',ephemeral=True)
  @bot.event
  async def on_ready():
   if not getattr(bot,'synced',False):
    await tree.sync(guild=guild);bot.synced=True
 try:bot.run(token,log_level=20)
 finally:db.close()

def selftest():
 import tempfile
 assert len(HELLO)==9 and len(set(NAMES.values()))==4
 db=sqlite3.connect(':memory:');db.execute('CREATE TABLE ranks(uid INTEGER PRIMARY KEY,xp INTEGER,last INTEGER)');init_rank_state(db)
 for i in range(250): score=xp(db,1,1000+i*61)
 assert score==(250,30) and xp(db,1,1001+249*61) is None
 rss=b'<rss><channel><item><title>Hello</title><link>https://example.org/a</link></item><item><title>Reject</title><link>http://example.org/b</link></item></channel></rss>'
 assert read_feed(rss)==[('Hello','https://example.org/a')]
 assert read_feed(b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Atom</title><link href="https://example.org/atom"/></entry></feed>')==[('Atom','https://example.org/atom')]
 for f in (lambda:read_feed(b'<!DOCTYPE e><e/>'),lambda:fetch('https://example.com/feed',{'example.org'})):
  try:f();raise AssertionError('unsafe input accepted')
  except ValueError:pass
 with tempfile.TemporaryDirectory() as work:
  root=Path(work).resolve(); (root/'Track.wav').touch()
  assert track(root,'Track.wav') == root/'Track.wav'
  for bad in ['../Track.wav','https://example.org/Track.wav','not-found.wav']:
   try:track(root,bad);raise AssertionError('unsafe track accepted')
   except ValueError:pass
 print('PASS: 9 translations, bot names, XP/cooldown, RSS/Atom, XML and host denial, local audio validation.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=[*NAMES,'selftest']);p.add_argument('--config',default='config.json');a=p.parse_args()
 if a.mode=='selftest':selftest()
 else:
  try:
   c=json.loads(Path(a.config).read_text(encoding='utf-8'))
   if not isinstance(c,dict):raise ValueError()
   positive=lambda v:type(v) is int and 0<v<2**64
   complete=lambda d,k:isinstance(d,dict) and set(d)==set(k) and all(positive(v) for v in d.values())
   valid=positive(c.get('guild_id'))
   if a.mode=='welcome':valid=valid and type(c.get('welcome_card_enabled',False)) is bool and complete(c.get('language_roles'),HELLO) and complete(c.get('welcome_channels'),HELLO) and len(set(c['language_roles'].values()))==9
   if a.mode=='welcome' and c.get('welcome_public_channel_id') is not None:
    grace=c.get('welcome_language_grace_seconds',90)
    if not positive(c['welcome_public_channel_id']) or type(grace) is not int or not 30<=grace<=300:raise ValueError()
   if a.mode=='rank':
    from pulse_widget import validate
    validate(c.get('pulse_widget'))
    channels=c.get('rank_channel_ids')
    stats_channels=c.get('server_stats_channel_ids')
    if stats_channels is not None and (not isinstance(stats_channels,list) or not all(positive(v) for v in stats_channels)):raise ValueError()
    valid=valid and type(c.get('server_stats_enabled',False)) is bool and isinstance(channels,list) and bool(channels) and all(positive(v) for v in channels) and complete(c.get('rank_roles'),map(str,LEVELS)) and len(set(c['rank_roles'].values()))==3
   if a.mode=='news':
    if type(c.get('news_private_only',True)) is not bool:raise ValueError()
    feeds=c.get('feeds');hosts=c.get('allowed_feed_hosts')
    valid=valid and positive(c.get('news_channel_id')) and isinstance(hosts,list) and all(isinstance(h,str) and re.fullmatch(r'[a-z0-9][a-z0-9.-]+[.][a-z][a-z0-9-]+',h) for h in hosts) and isinstance(feeds,list) and 1<=len(feeds)<=10
    if valid:
     for url in feeds:
      if not isinstance(url,str):raise ValueError()
      u=urlsplit(url)
      if u.scheme!='https' or u.hostname not in hosts or u.username or u.port not in (443,None) or u.fragment:raise ValueError()
   if a.mode=='music':valid=valid and all(positive(c.get(k)) for k in ('music_command_channel_id','music_voice_channel_id')) and isinstance(c.get('music_dir','music'),str)
   if not valid:raise ValueError()
  except (ValueError,OSError) as exc:p.exit(2,'Invalid configuration for selected mode; fill out config.example.json first.\n')
  run(a.mode,c)

