"""Explicit finite preview polling, plus a gated injected delivery handoff."""
import argparse,json,os,sqlite3,time
from pathlib import Path
import patch_poll_preview as p
from patch_delivery import deliver
OK_POLL={'cached','rate-limited','unchanged','first-run-silent','checked','invalid-results'}
PHASE={'disabled','held-pending','held-ambiguous','held-delivered','held-existing',
 'no-private-provider','invalid-release-id','not-reviewable','invalid-release',
 'wrong-webhook','not-private','guard-unavailable','delivered','ambiguous'}
def redact_event(poll,delivery,count):
    # Construct only known-safe status, not from provider prose, URLs, exception details, or headers.
    return {'poll':poll if poll in OK_POLL else 'source-unavailable',
            'delivery':delivery if delivery in PHASE else 'not-attempted',
            'candidate_count':count if type(count) is int and count>=0 else 0,
            'utc_epoch':int(time.time())}
def run_cycle(db,*,fetcher=p.fetch,now=None,explicit_enable=False,approved_release_id=None,adapters=None):
    if explicit_enable is not True:adapters=None
    try:poll=p.cycle(db,fetcher,now)
    except (ValueError,TypeError,OSError,sqlite3.Error):return redact_event('source-unavailable','disabled',0)
    count=db.execute("SELECT COUNT(*) FROM release_state WHERE status='review'").fetchone()[0]
    phase='disabled'
    # No automatic selection. An operator must review and explicitly pin a candidate ID.
    if explicit_enable is True and approved_release_id is not None and adapters and poll in ('checked','cached','unchanged'):
        phase=deliver(db,approved_release_id,adapters['webhook_id'],enabled=True,provider=adapters['provider'],
                      transport=adapters['transport'],privacy_probe=adapters['privacy_probe'])
    return redact_event(poll,phase,count)
def write_health(path,value):
    temp=path.with_name(path.name+'.'+str(os.getpid())+'.tmp')
    temp.write_text(json.dumps(value),encoding='utf-8')
    os.replace(temp,path)
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--db',type=Path,required=True)
    a.add_argument('--health',type=Path)
    a.add_argument('--cycles',type=int,default=0,choices=range(5))
    a.add_argument('--interval',type=int,default=p.MIN_GAP)
    u=a.parse_args()
    if not p.MIN_GAP<=u.interval<=3600:a.error('interval must be 900–3600 seconds')
    with p.connect(u.db) as db:
        if u.cycles==0:
            row=db.execute("SELECT COUNT(*) FROM release_state WHERE status='review'").fetchone()
            status=redact_event('dry-run','disabled',row[0]);status['poll']='dry-run-no-network'
            print(json.dumps(status))
            if u.health:write_health(u.health,status)
            return
        for n in range(u.cycles):
            if n:time.sleep(u.interval)
            status=run_cycle(db)
            print(json.dumps(status),flush=True)
            if u.health:write_health(u.health,status)
if __name__=='__main__':main()
