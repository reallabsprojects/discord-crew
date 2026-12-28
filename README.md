![Real Labs Discord Crew — website showcase cover](assets/discord-crew-release-cover.png)

[Live showcase / سایت معرفی](https://reallabsprojects.github.io/discord-crew/) · [Latest web preview / آخرین پیش‌نمایش وب](https://github.com/reallabsprojects/discord-crew/releases/tag/web-v0.1.1-preview.1) · [Web source ZIP](https://github.com/reallabsprojects/discord-crew/releases/download/web-v0.1.1-preview.1/Discord-Crew-Web-v0.1.1-preview.1-Source.zip) · [SHA256](https://github.com/reallabsprojects/discord-crew/releases/download/web-v0.1.1-preview.1/Discord-Crew-Web-v0.1.1-preview.1-SHA256SUMS.txt)

> This web preview only changes the static showcase; it does not deploy or update Discord bots. / این پیش‌انتشار فقط سایت معرفی را به‌روزرسانی می‌کند، نه بات‌ها یا سرور دیسکورد.

# Real Labs Discord Crew

A bilingual introduction to six Real Labs Discord tools. Choose a character to
read its introduction, review what was tested, or try a simulated example.
The root website is a static showcase. The site does not connect to Discord or
include bot executables, credentials, or invitations. Scout belongs to Signal;
Patch is a webhook integration.

معرفی تعاملی شش ابزار دیسکورد Real Labs، به فارسی و انگلیسی. نمونه‌های سایت
شبیه‌سازی‌شده‌اند. وب‌سایت اصلی به دیسکورد وصل نمی‌شود؛ سورس عمومی قدیمی بات‌ها در پوشهٔ جداگانهٔ زیر نگهداری شده است.

For the separate bot source and setup guide, see the [0.3.2 public preview](https://github.com/reallabsprojects/discord-crew/releases/tag/bots-v0.3.2-preview.2) and use the package linked in the release notes. The release-tag automatic GitHub source archives are for this showcase. The main branch also contains the exact previously public archived files in [bot-preview/](bot-preview/IMPORT-PROVENANCE.md), separate from the website. The preview does not guarantee live bot availability.

بستهٔ جداگانهٔ سورس و راه‌اندازی بات‌ها در [پیش‌انتشار عمومی ۰٫۳٫۲](https://github.com/reallabsprojects/discord-crew/releases/tag/bots-v0.3.2-preview.2) و از لینک داخل توضیحات قابل دریافت است. آرشیو خودکار تگ انتشار مربوط به سایت معرفی است؛ شاخهٔ اصلی نیز نسخهٔ عمومی قدیمی را به‌صورت جدا در [bot-preview/](bot-preview/IMPORT-PROVENANCE.md) نگه می‌دارد. این بسته آنلاین‌بودن بات‌ها را تضمین نمی‌کند.

Open `index.html` or serve this directory with
`python3 -m http.server 8080 --bind 127.0.0.1`. Example deep link:
`?lang=en&bot=query`. Optional browser narration uses a compatible local voice,
if installed. GitHub Pages serves the root of the main branch directly.

Official Real Labs identity: 34B / 07 V3. Brand and artwork: Amir Mirbagheri · Real Labs. Vazirmatn is provided under
the SIL Open Font License included in `assets/OFL-Vazirmatn.txt`.

QA: `node --check app.js`; optionally run `python3 tests/browser.py` with
Playwright and Chromium (set `CHROME_BIN` to an installed browser).

### Keyboard navigation

Desktop sidebar: use Up/Down to switch bots. Compact three-column layout:
use Left/Right for the previous/next bot, or Up/Down to switch rows.
Home/End always select the first/last bot. These directions match the
visible tab order in both languages.

در نوار کناری دسکتاپ با کلیدهای بالا و پایین بات را عوض کنید. در چیدمان
سه‌ستونهٔ موبایل، چپ و راست به بات قبل و بعد می‌روند و بالا و پایین ردیف را
عوض می‌کنند. کلیدهای Home و End به اولین و آخرین بات می‌روند.

## Rights and security | حقوق اثر و امنیت

[Rights notice](NOTICE.md) · [Security information](SECURITY.md) · [Vazirmatn OFL 1.1](assets/OFL-Vazirmatn.txt). Original project code and artwork remain rights-reserved; no additional open-source grant is made. The bundled fonts retain their separate OFL terms. The public bot archive retains its original notice and checksum; do not mistake it for the running service.

[حقوق اثر](NOTICE.md) · [اطلاعات امنیتی](SECURITY.md). مجوز جدید متن‌باز برای کد و آثار بصری اصیل صادر نشده است؛ مجوز مستقل فونت وزیرمتن پابرجاست. پیش‌انتشار بات‌ها از سرویس زنده جداست.

[Release readiness checklist / چک‌لیست انتشار و وضعیت آزمون‌ها](RELEASE_CHECKLIST.md)

[Preview troubleshooting and recovery / راهنمای رفع مشکل و بازگردانی](docs/preview-support.md) · [Contribution guide / راهنمای مشارکت](CONTRIBUTING.md) · [Security reporting / گزارش امنیتی](SECURITY.md).

## Start exploring in about 60 seconds

Open official static Pages showcase, switch FA/EN and keyboard navigation; no account token or bot test.

This is a short orientation, not an installation-time promise. Prepare documented prerequisites before running local examples. See the [release readiness checklist](RELEASE_CHECKLIST.md) for known limits and exact version evidence.

[Roadmap and feedback priorities](ROADMAP.md) · [راهنمای فارسی](README.fa.md)

**Feedback:** Report language or keyboard navigation issue with browser/screen width, no token. [Issues](https://github.com/reallabsprojects/discord-crew/issues). Use SECURITY for vulnerability reports; no private data.
