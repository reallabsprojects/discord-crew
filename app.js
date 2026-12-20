"use strict";
const d=document,$=s=>d.querySelector(s);
const bots=[
["Orbit","01","Member language role → welcome","Server onboarding","خوش‌آمدگویی سرور","I help new members get oriented. My plan is to welcome people in their chosen language.","من به عضوهای تازه کمک می‌کنم مسیرشان را پیدا کنند. هدفم این است که به زبان انتخابی خودشان خوش‌آمد بگویم.","Connected and sent a private start message.","اتصال و ارسال پیام شروع خصوصی تأیید شد.","Automatic welcome for a new member has not been verified.","خوش‌آمدگویی خودکار به عضو تازه هنوز تأیید نشده.","Welcome! Pick a language and start here.","خوش آمدی! زبانت را انتخاب کن و از اینجا شروع کن."],
["Pulse","02","/serverstats","Server overview","نمای کلی سرور","I show a quick snapshot of your server so you can check its size without counting members, channels and roles yourself.","من یک تصویر سریع از سرور می‌دهم تا لازم نباشد عضوها، کانال‌ها و نقش‌ها را دستی بشماری.","The /serverstats command answered in the private lab.","فرمان ⁦/serverstats⁩ در آزمایشگاه خصوصی پاسخ داد.","Activity ranks are not enabled.","رتبه‌بندی براساس فعالیت فعال نیست.","Demo totals: 24 members · 7 channels · 4 roles.","آمار نمونه: ۲۴ عضو · ۷ کانال · ۴ نقش."],
["Signal","03","/scout period:weekly language:fa","News and discoveries","خبر و کشف پروژه","I collect technology and AI updates from approved feeds. Scout is my feature for reviewed GitHub shortlists, not another app.","من خبرهای فناوری و هوش مصنوعی را از خوراک‌های مجاز جمع می‌کنم. اسکات (Scout) قابلیت من برای گزیدهٔ بازبینی‌شدهٔ گیت‌هاب است، نه یک برنامهٔ جدا.","Private startup and local fetches from the GitHub Blog and OpenAI were verified. Scout passed 17 synthetic local tests.","شروع خصوصی و دریافت محلی از وبلاگ رسمی گیت‌هاب و OpenAI تأیید شد. اسکات ۱۷ آزمون محلی با دادهٔ ساختگی گذراند.","Automatic posting and live Scout use are not verified.","انتشار خودکار و کارکرد زندهٔ اسکات تأیید نشده‌اند.","Weekly sample · 2 placeholder projects · locally simulated, not a live GitHub search.","نمونهٔ هفتگی · دو پروژهٔ ساختگی · شبیه‌سازی محلی، نه جست‌وجوی زندهٔ گیت‌هاب."],
["Tempo","04","/labplay · /labstop","Approved audio","صدای مجاز","I am designed to play an approved audio file in a voice channel without an external streaming service.","من برای پخش فایل صوتیِ مجاز در کانال صوتی ساخته شده‌ام، بدون نیاز به سرویس استریم بیرونی.","A one-second private transport test succeeded.","آزمون انتقال صوت یک‌ثانیه‌ای در محیط خصوصی موفق بود.","The music runtime is not enabled.","اجرای پخش موسیقی فعال نشده است.","Sample queue: one approved clip. No voice channel was joined.","صف نمونه: یک قطعهٔ تأییدشده. به هیچ کانال صوتی وارد نشدیم."],
["Patch","05","GitHub release → Discord webhook","Release announcements","اعلان انتشار","I turn release details into a short announcement: project, version, link and a clear pre-release label. I use a webhook, not a slash command.","من مشخصات انتشار را به یک اعلان کوتاه تبدیل می‌کنم: پروژه، نسخه، لینک و برچسب روشن پیش‌انتشار. من وبهوکم، نه بات دارای فرمان اسلش.","A synthetic webhook send passed in the private lab.","ارسال آزمایشی وبهوک با دادهٔ ساختگی در محیط خصوصی موفق بود.","A real GitHub workflow is not connected.","گردش‌کار واقعی GitHub هنوز متصل نیست.","Example release · v0.2.0-rc.1 · pre-release · no message sent.","انتشار نمونه · v0.2.0-rc.1 · پیش‌انتشار · هیچ پیامی ارسال نشد."],
["Query","06","/ask question:…","Private questions","پرسش خصوصی","I answer authorized questions privately using a local model when the bot is running.","وقتی فعال باشم، با یک مدل محلی به سؤال‌های مجاز، خصوصی پاسخ می‌دهم.","A private Discord /ask test returned a Persian answer from a local Qwen model on Windows.","آزمون خصوصی ⁦/ask⁩ در دیسکورد، از مدل محلی Qwen روی ویندوز پاسخ فارسی گرفت.","The bot is not running as a permanent service or accepting public questions.","بات هنوز شبانه‌روزی اجرا نمی‌شود و سؤال عمومی نمی‌پذیرد.","Example only: Keep one backup on a separate device, and try restoring a file before you need it.","پاسخ نمونه: یک نسخهٔ پشتیبان روی دستگاهی جدا نگه دار و بازیابی یک فایل را از قبل امتحان کن."]
];
const strings={
fa:["رفتن به معرفی بات‌ها","یک سرور.<br><em>شش دستیار.</em>","برای هر بخش سرور، یک نقش مشخص؛ از خوش‌آمدگویی و آمار تا خبر، صدا، انتشار و پاسخ خصوصی.","با تیم آشنا شو","۰۱ / انتخاب نقش","با کدوم دستیار شروع کنیم؟","هر دستیار به زبان خودش معرفی می‌شود. نمونه‌ها محلی و شبیه‌سازی‌شده‌اند.","نمونه، نه اتصال زنده","این سایت به دیسکورد وصل نمی‌شود. نمونه‌ها درخواست واقعی، پیام یا تغییری در سرور ایجاد نمی‌کنند.","متن همیشه در دسترس است","دکمهٔ شنیدن فقط در صورت وجود صدای محلی سازگار در خود مرورگر کار می‌کند.","طراح و سازنده: امیر میرباقری · Real Labs","بازگشت به بالا ↑","آنچه تأیید شده","آنچه هنوز آماده نیست","نمونهٔ محلی","نمونه را اجرا کن","شنیدن معرفی","توقف صدا","صدای محلی سازگار پیدا نشد؛ متن معرفی در همین صفحه است.","نمونهٔ شبیه‌سازی‌شده؛ ارتباطی با دیسکورد برقرار نمی‌شود.","نمایش دوبارهٔ نمونه","English"],
en:["Skip to the crew","One server.<br><em>Six assistants.</em>","A clear role for every part of your server: onboarding, stats, news, audio, releases and private questions.","Meet the crew","01 / SELECT A ROLE","Who should we meet first?","Hear from each assistant in its own words. All examples are simulated locally.","Preview, not a live connection","This website does not connect to Discord. Demos do not make real requests, post messages or change a server.","The script is always available","Playback only works when your browser offers a compatible local voice.","Created and designed by Amir Mirbagheri · Real Labs","Back to top ↑","Verified so far","Not ready yet","Local demo","Run example","Read intro aloud","Stop audio","No compatible local voice was found. The written intro remains available.","Simulated example; no Discord connection.","Run example again","فارسی"]};
let lang="fa",current=0,playing=false;
// Match the CSS breakpoint: a vertical sidebar becomes a left-to-right 3-column grid.
const compactTabs=matchMedia("(max-width: 600px)");
const syncTabOrientation=()=>$("#tabs").setAttribute("aria-orientation",compactTabs.matches?"horizontal":"vertical");
compactTabs.addEventListener("change",syncTabOrientation);
syncTabOrientation();
function moveTab(event,i){
 const compact=compactTabs.matches, n=bots.length;
 let target;
 switch(event.key){
  case "Home":target=0;break;
  case "End":target=n-1;break;
  case "ArrowUp":target=i-(compact?3:1);break;
  case "ArrowDown":target=i+(compact?3:1);break;
  case "ArrowLeft":if(!compact)return;target=i-1;break;
  case "ArrowRight":if(!compact)return;target=i+1;break;
  default:return;
 }
 event.preventDefault();
 selectBot((target+n)%n,true);
}
const ids={0:"#skip",7:"#limit-title",8:"#limit-copy",9:"#voice-title",10:"#voice-copy",11:"#credit"};
(function readURL(){const q=new URLSearchParams(location.search); if(q.get("lang")==="en")lang="en"; const i=bots.findIndex(b=>b[0].toLowerCase()===q.get("bot"));if(i>-1)current=i;})();
function setURL(){try{const u=new URL(location.href);u.searchParams.set("lang",lang);u.searchParams.set("bot",bots[current][0].toLowerCase());history.replaceState(null,"",u);}catch{}}
function mk(tag,val="",cls=""){const el=d.createElement(tag);el.textContent=val;if(cls)el.className=cls;return el;}
function speechStopped(){playing=false;const b=$("#speak");if(b)b.textContent=strings[lang][17];}
function halt(){if(typeof speechSynthesis!=="undefined")speechSynthesis.cancel();speechStopped();}
function resetAnnounce(){ $("#announce").textContent="";}
function readIntro(line){
 const t=strings[lang], msg=$("#voice-msg");
 if(playing){halt();msg.textContent="";return;}
 const voice=typeof speechSynthesis!=="undefined"&&speechSynthesis.getVoices().find(v=>v.localService&&v.lang.toLowerCase().split(/[-_]/)[0]===lang);
 if(!voice||typeof SpeechSynthesisUtterance==="undefined"){msg.textContent=t[19];return;}
 try{const u=new SpeechSynthesisUtterance(line);u.voice=voice;u.lang=voice.lang;u.onend=speechStopped;u.onerror=()=>{speechStopped();msg.textContent=t[19];};playing=true;$("#speak").textContent=t[18];msg.textContent="";speechSynthesis.speak(u);}catch{halt();msg.textContent=t[19];}
}
function selectBot(i,focus){
 halt();resetAnnounce();current=i;render();setURL();if(focus)$("#tab-"+i).focus();
}
function render(){
 const t=strings[lang], fa=lang==="fa", b=bots[current];
 d.documentElement.lang=lang;d.documentElement.dir=fa?"rtl":"ltr";
 Object.entries(ids).forEach(([i,selector])=>$(selector).textContent=t[i]);
 $("#title").textContent=b[0].toLowerCase();
 $("#subtitle").textContent=b[fa?4:3];
 $("#crew-title").textContent=fa?"به کانال "+b[0]+" خوش اومدی":"Welcome to #"+b[0].toLowerCase();
 $("#crewdesc").textContent=fa?"با این دستیار آشنا شو و نمونهٔ محلیش رو امتحان کن.":"Meet the bot, then run a local example.";
 $("#sectionlabel").textContent=fa?"کانال‌های معرفی":"CREW CHANNELS";
 $("#preview-label span").textContent=fa?"دموی محلی":"Local preview";
 $("#studio-label").textContent=fa?"استودیوی مستقل":"Independent studio";
 $("#thread-label").textContent=fa?"معرفی بات":"CREW INTRODUCTION";
 $("#cta").textContent=$("#inspector-label").textContent=fa?"دربارهٔ این محیط":"ABOUT THIS PREVIEW";
 $("#brand-lockup").src=fa?"assets/real-labs-fa.svg":"assets/real-labs.svg?v=34b07-v3";
 const jumps=d.querySelectorAll(".rail-jump");
 jumps[0].setAttribute("aria-label",fa?"کانال‌های معرفی":"Crew channels");
 jumps[1].setAttribute("aria-label",fa?"دربارهٔ این محیط":"About this preview");
 const l=$("#lang"); l.textContent=t[22];l.lang=fa?"en":"fa";l.setAttribute("aria-label",fa?"Switch to English":"نمایش به فارسی");
 const list=$("#tabs");list.replaceChildren();
 bots.forEach((v,i)=>{const a=mk("button","","chan"),img=mk("img");img.src="assets/"+v[0]+".svg";img.alt="";img.width=27;img.height=27;a.id="tab-"+i;a.type="button";a.setAttribute("role","tab");a.setAttribute("aria-controls","bot-panel");a.setAttribute("aria-selected",String(i===current));a.tabIndex=i===current?0:-1;a.setAttribute("aria-label",v[0]);const hash=mk("span","#","chan-hash");hash.setAttribute("aria-hidden","true");a.append(hash,img,mk("bdi",v[0]));a.onclick=()=>selectBot(i,true);a.onkeydown=e=>moveTab(e,i);list.append(a);});
 const panel=$("#bot-panel");panel.replaceChildren();panel.setAttribute("aria-labelledby","tab-"+current);
 const bio=mk("div"), head=mk("div","","bothead"),portrait=mk("img","","portrait"), text=mk("div");
 portrait.src="assets/"+b[0]+".svg";portrait.alt="";portrait.width=75;portrait.height=75;
 const name=mk("h3");name.append(mk("bdi",b[0]+" RealLabs"));text.append(name,mk("span",current===4?"WEBHOOK":"APP","app-badge"),mk("p",b[fa?4:3],"role"));head.append(portrait,text);
 const line=b[fa?6:5],status=mk("div","","status"),vp=mk("p"),np=mk("p");vp.append(mk("b",t[13]),d.createTextNode(b[fa?8:7]));np.append(mk("b",t[14]),d.createTextNode(b[fa?10:9]));status.append(vp,np);
 const controls=mk("div","","actions"),speak=mk("button",t[17]), msg=mk("p");speak.id="speak";speak.type="button";speak.onclick=()=>readIntro(line);msg.id="voice-msg";msg.setAttribute("role","status");controls.append(speak);bio.append(head,mk("p",line,"intro"),status,controls,msg);
 const console=mk("div","","console"),cmd=mk("code",b[2]),pre=mk("pre"),run=mk("button",t[16],"run"),out=mk("output");pre.append(cmd);if(fa&&current===0){cmd.textContent='انتخاب نقش زبان ← خوش‌آمد';cmd.className='rtl-command';}run.type="button";out.hidden=true;out.setAttribute("aria-live","polite");run.onclick=()=>{out.hidden=false;out.textContent=b[fa?12:11];run.textContent=t[21];};console.append(mk("h3",t[15]),mk("p",t[20]),pre,run,out);panel.append(bio,console);
}
$("#lang").onclick=()=>{halt();resetAnnounce();lang=lang==="fa"?"en":"fa";render();setURL();$("#lang").focus();};
addEventListener("pagehide",halt);
render();
