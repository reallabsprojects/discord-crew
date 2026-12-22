"""GitHub public project shortlist; generates reviewable Discord payloads, never posts."""
import argparse, datetime as dt, json, os, re
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request

TEXT = {
'fa': ('انتخاب‌های گیت‌هاب','هفتگی','ماهانه','همهٔ دوران','ستاره','زبان','مجوز','توضیح ثبت نشده'),
'en': ('GitHub picks','weekly','monthly','all-time','stars','language','license','No description supplied'),
'ru': ('Подборка GitHub','за неделю','за месяц','за всё время','звёзд','язык','лицензия','Нет описания'),
'tr': ('GitHub seçkisi','haftalık','aylık','tüm zamanlar','yıldız','dil','lisans','Açıklama yok'),
'ar': ('مختارات GitHub','أسبوعية','شهرية','على الإطلاق','نجمة','اللغة','الترخيص','لا يوجد وصف'),
'zh': ('GitHub 精选','每周','每月','历史总榜','星标','语言','许可证','暂无项目简介'),
'ko': ('GitHub 추천 프로젝트','주간','월간','전체 기간','스타','언어','라이선스','프로젝트 설명 없음'),
'fr': ('Sélection GitHub','hebdomadaire','mensuelle','historique','étoiles','langage','licence','Aucune description'),
'de': ('GitHub-Empfehlungen','wöchentlich','monatlich','insgesamt','Sterne','Sprache','Lizenz','Keine Beschreibung'),
}
PERIODS={'weekly':(7,1),'monthly':(30,2),'all-time':(None,3)}
SCOUT_COLOR=0xFFBD65
PENDING=dict(zip(TEXT,('ترجمه در انتظار بازبینی است','Translation pending review','Перевод требует проверки','Çeviri inceleme bekliyor','الترجمة بانتظار المراجعة','译文待审核','번역 검토 대기','Traduction à vérifier','Übersetzung ausstehend')))
class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*a,**kw): return None
def api(mode, today):
    days,_=PERIODS[mode]
    q='is:public archived:false fork:false stars:>0'
    if days:
        q+=f' created:>={(today-dt.timedelta(days=days-1)).isoformat()}'
    token=os.environ.get('SCOUT_GITHUB_TOKEN')
    headers={'Accept':'application/vnd.github+json','User-Agent':'Scout-RealLabs/1.0'}
    if token: headers['Authorization']='Bearer '+token
    url='https://api.github.com/search/repositories?'+urlencode({'q':q,'sort':'stars','order':'desc','per_page':30})
    with build_opener(NoRedirect()).open(Request(url,headers=headers),timeout=15) as result:
        response=json.loads(result.read(2_000_000))
    if response.get('incomplete_results') is not False:
        raise ValueError('GitHub returned an incomplete search; try later')
    return response['items']

def clean(value, cap):
    # Plain factual text: avoid Markdown links, embeds and notification mentions.
    text=' '.join(str(value).split())
    text=re.sub(r'https?://\S+','',text)
    text=re.sub(r'[@<>`*_~|]','',text)
    return text[:cap].strip()

def prepare(items,mode,localizations,today):
    if not isinstance(items,list) or not isinstance(localizations,dict):
        raise ValueError('Invalid input schema')
    seen=set(); selected=[]
    for r in sorted((r for r in items if isinstance(r,dict) and type(r.get('stargazers_count')) is int and r['stargazers_count']>=0),key=lambda r:(-r['stargazers_count'],str(r.get('full_name','')).lower())):
        slug=r.get('full_name','')
        if not isinstance(slug,str) or not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+',slug) or slug.casefold() in seen:
            continue
        if slug.split('/')[0].casefold()=='reallabsprojects' or r.get('private') or r.get('archived') or r.get('fork'):
            continue
        seen.add(slug.casefold());selected.append(r)
        if len(selected)==10:break
    results={}
    for lang,labels in TEXT.items():
        name,weekly,monthly,overall,stars,language,license_,missing=labels
        entries=[];todo=[]
        for i,r in enumerate(selected,1):
            slug=r['full_name'];desc=clean(r.get('description') or '',230)
            translations=localizations.get(slug,{})
            raw=translations.get(lang,'') if isinstance(translations,dict) else ''
            supplied=clean(raw,300) if isinstance(raw,str) else ''
            if supplied:
                use=supplied
            elif not desc:
                use=missing
            else:
                todo.append(slug)
                use=PENDING[lang]
            entries.append({'title':f'{i:02}. {slug}'[:250],'url':'https://github.com/'+slug,'color':SCOUT_COLOR,
                'description':f'{use}\n★ {int(r.get("stargazers_count",0)):,} {stars} · {language}: {clean(r.get("language") or "—",32)} · {license_}: {clean((r.get("license") or {}).get("spdx_id") or "—",32)}'})
        label=labels[PERIODS[mode][1]]
        # 2 posts of at most 5 embeds, leaving room below Discord's character ceiling.
        msgs=[{'username':'Scout RealLabs','content':f'{name} · {label} · {today.isoformat()} ({n//5+1}/{(len(entries)+4)//5})','allowed_mentions':{'parse':[]},'embeds':entries[n:n+5]} for n in range(0,len(entries),5)]
        results[lang]={'ready_for_review':bool(entries) and not todo,'needs_localized_description':todo,'ranking_metric':'observed_total_stars','created_window_days':PERIODS[mode][0],'snapshot_date_utc':today.isoformat(),'messages':msgs}
    return results

def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=PERIODS);p.add_argument('--fixture',type=Path)
    p.add_argument('--translations',type=Path);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    today=dt.datetime.now(dt.timezone.utc).date()
    items=json.loads(a.fixture.read_text()) if a.fixture else api(a.mode,today)
    translations=json.loads(a.translations.read_text()) if a.translations else {}
    output=prepare(items,a.mode,translations,today)
    a.out.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding='utf-8')
    print(f'{sum(v["ready_for_review"] for v in output.values())}/9 language drafts ready for review.')
if __name__=='__main__':main()
