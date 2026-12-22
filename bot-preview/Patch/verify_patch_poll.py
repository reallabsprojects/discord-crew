import datetime as dt,tempfile
from pathlib import Path
import patch_poll_preview as p
now=20000000
def row(i,seconds,url=None,draft=False,pre=False):
 return dict(id=i,tag_name=f'v{i}',html_url=url or f'https://github.com/reallabsprojects/RealCreativeX/releases/tag/v{i}',published_at=dt.datetime.fromtimestamp(now+seconds,dt.timezone.utc).isoformat(),draft=draft,prerelease=pre)
with tempfile.TemporaryDirectory() as d:
 path=Path(d)/'state.sqlite3'; c=p.connect(path)
 assert p.cycle(c,lambda e:([row(1,-100)],'tag1',0),now)=='first-run-silent'
 c.close();c=p.connect(path)
 assert p.cycle(c,lambda e:None,now+1)=='cached'
 def f(e): return [row(1,-100),row(2,600,pre=True),row(3,-10000)],'tag2',0
 assert p.cycle(c,f,now+901)=='checked'
 assert p.cycle(c,f,now+1802)=='checked'
 out=p.report(c,'test');assert out['baseline_count']==2 and out['candidate_count']==1
 assert out['candidates'][0]['prerelease'] and not out['destination']['send_enabled']
 assert p.cycle(c,lambda e:(None,'tag2',2700),now+2800)=='rate-limited'
 assert p.cycle(c,lambda e:None,now+4800)=='cached'
 for item in (row(1,-1,'https://evil.test/release'),row(1,-1,draft=True),row(1,600)):
  assert p.clean(item,now) is None
 c.close()
print('PASS: restart dedup, retrospective suppression, prerel label, request pacing, rate limit, strict source and draft/future guards.')

