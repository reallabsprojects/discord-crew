![Real Labs Discord Crew — website showcase cover](assets/discord-crew-release-cover.png)

[Live showcase / سایت معرفی](https://reallabsprojects.github.io/discord-crew/) · [Latest web preview / آخرین پیش‌نمایش وب](https://github.com/reallabsprojects/discord-crew/releases/tag/web-v0.1.1-preview.1) · [Web source ZIP](https://github.com/reallabsprojects/discord-crew/releases/download/web-v0.1.1-preview.1/Discord-Crew-Web-v0.1.1-preview.1-Source.zip) · [SHA256](https://github.com/reallabsprojects/discord-crew/releases/download/web-v0.1.1-preview.1/Discord-Crew-Web-v0.1.1-preview.1-SHA256SUMS.txt)

> This web preview only changes the static showcase; it does not deploy or update Discord bots. / این پیش‌انتشار فقط سایت معرفی را به‌روزرسانی می‌کند، نه بات‌ها یا سرور دیسکورد.

# Real Labs Discord Crew

A bilingual introduction to six Real Labs Discord tools. Choose a character to
read its introduction, review what was tested, or try a simulated example.
This is the website source only. The site does not connect to Discord or
include bot executables, credentials, or invitations. Scout belongs to Signal;
Patch is a webhook integration.

معرفی تعاملی شش ابزار دیسکورد Real Labs، به فارسی و انگلیسی. نمونه‌های سایت
شبیه‌سازی‌شده‌اند. این مخزن فقط سایت معرفی است و کد اجرایی بات‌ها را ندارد.

For the separate bot source and setup guide, see the [0.3.2 public preview](https://github.com/reallabsprojects/discord-crew/releases/tag/bots-v0.3.2-preview.2) and use the package linked in the release notes. The automatic GitHub source archives are for this showcase. The preview does not guarantee live bot availability.

بستهٔ جداگانهٔ سورس و راه‌اندازی بات‌ها در [پیش‌انتشار عمومی ۰٫۳٫۲](https://github.com/reallabsprojects/discord-crew/releases/tag/bots-v0.3.2-preview.2) و از لینک داخل توضیحات قابل دریافت است. آرشیو خودکار GitHub مربوط به سایت معرفی است؛ این بسته آنلاین‌بودن بات‌ها را تضمین نمی‌کند.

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
