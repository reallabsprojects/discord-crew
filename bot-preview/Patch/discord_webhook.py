import json
from urllib.request import build_opener,Request
from patch_poll_preview import NoRedirect
from patch_delivery import secret_endpoint

class DiscordWebhook:
    """Transport only. The delivery gate must provide identity and private-channel proof."""
    def __init__(self,exact_id):
        self.exact_id=exact_id
        self.opener=build_opener(NoRedirect())
    def _json(self,url,method,body=None):
        data=None if body is None else json.dumps(body).encode('utf-8')
        request=Request(url,data=data,method=method,headers={'Accept':'application/json','Content-Type':'application/json','User-Agent':'Patch-RealLabs/1.0'})
        try:
            with self.opener.open(request,timeout=10) as response:
                raw=response.read(32769)
            if len(raw)>32768:raise ValueError()
            value=json.loads(raw)
            if not isinstance(value,dict):raise ValueError()
            return value
        except Exception:
            # Raw URLs/header details and exception chains are not exposed by this adapter.
            raise RuntimeError('Discord webhook transport unavailable') from None
    def metadata(self,secret):
        return self._json(secret_endpoint(secret,self.exact_id),'GET')
    def post_wait(self,secret,body):
        return self._json(secret_endpoint(secret,self.exact_id)+'?wait=true','POST',body)

