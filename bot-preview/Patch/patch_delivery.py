"""One reviewed release at a time; no replay after receipt reservation."""
import re
import sqlite3
import time
from urllib.parse import urlsplit
from patch_poll_preview import OWNER,REPO,DEST

NAME='Patch RealLabs'
GUILD,CHANNEL=DEST['guild'],DEST['channel']

def secret_endpoint(value,expected_id):
    if not isinstance(value,str) or not re.fullmatch(r'[0-9]{16,20}',str(expected_id)):
        raise ValueError('Webhook ID is not configured')
    parts=urlsplit(value)
    if parts.scheme!='https' or parts.netloc!='discord.com' or parts.query or parts.fragment:
        raise ValueError('Webhook URL rejected')
    if not re.fullmatch(r'/api/(?:v10/)?webhooks/'+expected_id+r'/[A-Za-z0-9._-]{30,160}',parts.path):
        raise ValueError('Webhook URL rejected')
    return value

def matches(data,hook_id):
    return isinstance(data,dict) and str(data.get('id'))==hook_id and str(data.get('guild_id'))==GUILD and str(data.get('channel_id'))==CHANNEL and data.get('name')==NAME and data.get('type')==1

def private(meta,now):
    if not isinstance(meta,dict):return False
    checked=meta.get('checked_at')
    return (str(meta.get('guild_id'))==GUILD and str(meta.get('channel_id'))==CHANNEL and
            meta.get('everyone_view_explicitly_denied') is True and
            type(checked) in (float,int) and 0<=now-checked<=15)

def deliver(db,release_id,expected_id,*,enabled=False,provider=None,transport=None,privacy_probe=None,clock=time.time):
    if enabled is not True:return 'disabled'
    if not GUILD or not CHANNEL:return 'destination-unconfigured'
    if provider is None or transport is None or privacy_probe is None:return 'no-private-provider'
    if type(release_id) is not int or release_id<=0:return 'invalid-release-id'
    db.execute('CREATE TABLE IF NOT EXISTS patch_receipt (release_id INTEGER PRIMARY KEY, phase TEXT NOT NULL, discord_message_id TEXT)')
    db.commit()
    row=db.execute("SELECT tag,url,prerelease FROM release_state WHERE id=? AND status='review'",(release_id,)).fetchone()
    if not row:return 'not-reviewable'
    past=db.execute('SELECT phase FROM patch_receipt WHERE release_id=?',(release_id,)).fetchone()
    if past:return 'held-'+past[0]
    tag,url,pre=row
    if not re.fullmatch(r'[A-Za-z0-9._/+~-]{1,90}',tag) or not re.fullmatch(re.escape(f'https://github.com/{OWNER}/{REPO}/releases/tag/')+r'[A-Za-z0-9._/%+~-]+',url,re.I|re.ASCII):return 'invalid-release'
    # Provider returns credential only to caller memory. Do not retain or print exceptions.
    try:
        secret=secret_endpoint(provider(),expected_id)
        if not matches(transport.metadata(secret),expected_id):return 'wrong-webhook'
        if not private(privacy_probe(),clock()):return 'not-private'
    except Exception:return 'guard-unavailable'
    try:
        with db:db.execute('INSERT INTO patch_receipt VALUES (?,?,NULL)',(release_id,'pending'))
    except sqlite3.IntegrityError:return 'held-existing'
    marker='Pre-release' if pre else 'Release'
    body={'content':f'{marker}: {OWNER}/{REPO} · {tag}\n<{url}>','allowed_mentions':{'parse':[],'users':[],'roles':[],'replied_user':False}}
    try:
        result=transport.post_wait(secret,body)
        mid=result.get('id') if isinstance(result,dict) else None
        ok=(type(mid) is str and bool(re.fullmatch(r'[0-9]{16,20}',mid)) and str(result.get('channel_id'))==CHANNEL and str(result.get('webhook_id'))==expected_id and result.get('content')==body['content'])
    except Exception:ok=False
    with db:
        db.execute('UPDATE patch_receipt SET phase=?,discord_message_id=? WHERE release_id=?',('delivered' if ok else 'ambiguous',mid if ok else None,release_id))
    return 'delivered' if ok else 'ambiguous'
