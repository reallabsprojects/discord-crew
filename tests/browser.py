from functools import partial
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import os, threading, tempfile
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('QA_OUT','../out')).resolve();OUT.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def translate_path(self,path):
  return super().translate_path(path.replace('/project/','/',1))
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/project/'
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'),args=['--no-sandbox','--disable-dev-shm-usage'])
  for lang in ('fa','en'):
   for width in (320,390,1440):
    p=b.new_page(viewport={'width':width,'height':900})
    errors=[];offsite=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.on('request',lambda r: offsite.append(r.url) if not r.url.startswith(base) else None)
    response=p.goto(base+'?lang='+lang);assert response.status==200
    expect(p.locator('html')).to_have_attribute('dir','rtl' if lang=='fa' else 'ltr')
    expect(p.get_by_role('tab')).to_have_count(6)
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert p.locator('img').evaluate_all('(imgs)=>imgs.every(x=>x.complete&&x.naturalWidth>0)')
    for i,name in enumerate(('Orbit','Pulse','Signal','Tempo','Patch','Query')):
      p.get_by_role('tab',name=name).click(); panel=p.get_by_role('tabpanel')
      expect(panel.locator('h3').first).to_have_text(name+' RealLabs')
      assert len(panel.locator('.status').inner_text())>70
      panel.locator('button.run').click()
      expect(panel.locator('output')).to_be_visible()
      assert len(panel.locator('output').inner_text())>20
      assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
      if width==1440 and lang=='en' and name=='Signal':p.screenshot(path=str(OUT/'Discord-Lab-Crew-EN-Desktop.png'),full_page=True)
      if width==390 and lang=='fa' and name=='Pulse':p.screenshot(path=str(OUT/'Discord-Lab-Crew-FA-Phone.png'),full_page=True)
    p.reload();expect(p.get_by_role('tab',name='Query')).to_have_attribute('aria-selected','true')
    tab=p.get_by_role('tab',name='Query'); tab.focus();p.keyboard.press('Home');expect(p.get_by_role('tab',name='Orbit')).to_be_focused()
    layout=p.get_by_role('tablist')
    def key(key,name):
     p.keyboard.press(key)
     tab=p.get_by_role('tab',name=name)
     expect(tab).to_be_focused(timeout=1000)
     expect(tab).to_have_attribute('aria-selected','true')
     expect(p.get_by_role('tabpanel')).to_have_attribute('aria-labelledby',tab.get_attribute('id'))
     assert p.locator('#tabs [tabindex="0"]').count()==1
    expect(layout).to_have_attribute('aria-orientation','vertical' if width>600 else 'horizontal',timeout=1000)
    if width>600:
     key('ArrowRight','Orbit')
     key('ArrowDown','Pulse')
     key('ArrowUp','Orbit')
     key('ArrowUp','Query')
    else:
     key('ArrowRight','Pulse')
     key('ArrowDown','Patch')
     key('ArrowUp','Pulse')
     key('ArrowLeft','Orbit')
     key('ArrowLeft','Query')
    key('Home','Orbit')
    key('End','Query')
    p.set_viewport_size({'width':390 if width>600 else 1440,'height':900})
    expect(layout).to_have_attribute('aria-orientation','horizontal' if width>600 else 'vertical',timeout=1000)
    key('ArrowRight' if width>600 else 'ArrowDown','Orbit')
    p.set_viewport_size({'width':width,'height':900})
    p.locator('#lang').click();expect(p.locator('html')).to_have_attribute('lang','en' if lang=='fa' else 'fa')
    p.reload();expect(p.locator('html')).to_have_attribute('lang','en' if lang=='fa' else 'fa')
    p.evaluate('Object.defineProperty(window.speechSynthesis,"getVoices",{configurable:true,value:()=>[]})')
    p.locator('#speak').click(); assert len(p.locator('#voice-msg').inner_text())>20
    p.evaluate("""() => {window.voiceFixture=[];const s=window.speechSynthesis;Object.defineProperty(s,"getVoices",{configurable:true,value:()=>[{lang:document.documentElement.lang,localService:false}]});Object.defineProperty(s,"speak",{value:(u)=>window.voiceFixture.push(u.lang)});Object.defineProperty(s,"cancel",{value:()=>window.voiceFixture.push("cancel")});}""")
    p.locator("#speak").click(); assert not p.evaluate("window.voiceFixture.length")
    p.evaluate("""() => {const s=window.speechSynthesis;const v={lang:document.documentElement.lang,localService:true};Object.defineProperty(s,"getVoices",{configurable:true,value:()=>[v]});window.SpeechSynthesisUtterance=class{constructor(text){this.text=text}};}""")
    p.locator("#speak").click(); assert p.evaluate("window.voiceFixture[0]===document.documentElement.lang")
    p.locator("#speak").click(); assert p.evaluate("window.voiceFixture[1]==='cancel'")
    assert not errors and not offsite,(errors,offsite)
    p.close()
    print('PASS',lang,width,'six demos, six original assets, no overflow/error/external requests, keyboard, locale persistence and voice fallback',flush=True)
  b.close()
finally:server.shutdown()
