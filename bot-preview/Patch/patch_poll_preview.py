"""Read-only local Patch release preview: no Discord credentials or network writes."""
import os, argparse, datetime as dt, json, sqlite3, re, sys, time
from pathlib import Path
from urllib.request import build_opener,HTTPRedirectHandler,Request
from urllib.error import HTTPError
ROOT=Path(__file__).parent.resolve()
OWNER='reallabsprojects'
REPO='RealCreativeX'
URL=f'https://api.github.com/repos/{OWNER}/{REPO}/releases?per_page=30'
def configured_snowflake(name):
    value = os.getenv(name, "")
    return value if re.fullmatch(r"[0-9]{16,20}", value) else ""
DEST={'guild':configured_snowflake('PATCH_GUILD_ID'),'channel':configured_snowflake('PATCH_CHANNEL_ID'),'send_enabled':False}
MIN_GAP=900
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
def connect(path):
    c=sqlite3.connect(path)
    c.execute('CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    c.execute('CREATE TABLE IF NOT EXISTS release_state(id INTEGER PRIMARY KEY, tag TEXT, url TEXT, prerelease INTEGER, status TEXT)')
    return c
def get(c,k,f=None):
    r=c.execute('SELECT value FROM meta WHERE key=?',(k,)).fetchone()
    return r[0] if r else f
def put(c,k,v):
    c.execute('INSERT OR REPLACE INTO meta VALUES (?,?)',(k,str(v)))
def clean(item,now):
    if not isinstance(item,dict) or item.get('draft') is not False:return None
    rid,tag,link=(item.get(k) for k in ('id','tag_name','html_url'))
    if type(rid) is not int or rid<=0 or type(tag) is not str or len(tag)>90 or not re.fullmatch(r'[A-Za-z0-9._/+~-]+',tag) or not isinstance(link,str):return None
    if not re.fullmatch(re.escape(f'https://github.com/{OWNER}/{REPO}/releases/tag/')+r'[A-Za-z0-9._/%+~-]+',link,re.I|re.ASCII):return None
    try:
        published=dt.datetime.fromisoformat(item['published_at'].replace('Z','+00:00'))
        stamp=published.timestamp()
    except (TypeError,KeyError,AttributeError,ValueError):return None
    if published.tzinfo is None or stamp>now+300 or type(item.get('prerelease')) is not bool:return None
    return (rid,tag,link,int(item['prerelease']),stamp)
def fetch(etag):
    hdr={'Accept':'application/vnd.github+json','User-Agent':'Patch-RealLabs-Private/1.0'}
    if etag:hdr['If-None-Match']=etag
    try:
        with build_opener(NoRedirect()).open(Request(URL,headers=hdr),timeout=15) as r:
            body=r.read(1_500_001)
            if len(body)>1_500_000:raise ValueError('Bound exceeded')
            data=json.loads(body)
            if not isinstance(data,list) or len(data)>30 or any(not isinstance(x,dict) for x in data):raise ValueError('Invalid result')
            return data,r.headers.get('ETag'),0
    except HTTPError as e:
        if e.code==304:return None,etag,0
        if e.code in (403,429):
            vals=[MIN_GAP*2]
            for k,offset in [('Retry-After',0),('X-RateLimit-Reset',int(time.time()))]:
                raw=e.headers.get(k,'')
                if raw.isdigit():vals.append(int(raw)-offset)
            return None,etag,min(max(vals),86400)
        raise
def cycle(db,fetcher=fetch,now=None):
    now=int(time.time()) if now is None else int(now)
    # Reserve one request atomically even if a second process is launched.
    with db:
        db.execute('BEGIN IMMEDIATE')
        if now<int(get(db,'next_allowed','0')):return 'cached'
        put(db,'next_allowed',now+MIN_GAP)
    data,etag,delay=fetcher(get(db,'etag'))
    with db:
        if delay:
            put(db,'next_allowed',now+delay)
            return 'rate-limited'
        if data is None:return 'unchanged'
        rows=[x for r in data if (x:=clean(r,now)) is not None]
        if data and not rows:return 'invalid-results'
        first=get(db,'baseline') is None
        baseline=int(get(db,'baseline',str(now)))
        for rid,tag,link,pre,stamp in rows:
            state='baseline' if first or stamp<=baseline else 'review'
            db.execute('INSERT OR IGNORE INTO release_state VALUES (?,?,?,?,?)',(rid,tag,link,pre,state))
        if first:put(db,'baseline',now)
        if etag:put(db,'etag',etag)
        return 'first-run-silent' if first else 'checked'
def report(db,state):
    return {'state':state,'source':URL,'destination':DEST,'baseline_count':db.execute("SELECT COUNT(*) FROM release_state WHERE status='baseline'").fetchone()[0],
            'candidate_count':db.execute("SELECT COUNT(*) FROM release_state WHERE status='review'").fetchone()[0],
            'candidates':[{'version':tv,'url':u,'prerelease':bool(p)} for tv,u,p in db.execute("SELECT tag,url,prerelease FROM release_state WHERE status='review' ORDER BY id DESC LIMIT 10")]}
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('mode',choices=('preview','check-once'));a.add_argument('--db',type=Path,default=ROOT/'patch-preview.sqlite3');x=a.parse_args()
    with connect(x.db) as c:
        if x.mode=='preview':state='preview-no-network'
        else:
            try:state=cycle(c)
            except (OSError,ValueError,TypeError) as e:
                print(json.dumps({'state':'source-unavailable','kind':type(e).__name__}));return 2
        print(json.dumps(report(c,state),ensure_ascii=False))
        return 0
if __name__=='__main__':sys.exit(main())

