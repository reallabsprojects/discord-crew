# Contributing / مشارکت در بهبود

The root site is an interactive local showcase. `bot-preview/` preserves the previously public historical archive; it is not the live deployment. Avoid changing those reproduced archive bytes; document proposed runtime changes separately.

Starter tasks: report a broken public link, improve Persian/English wording or keyboard navigation, add alternative text, or document a reproducible local demo issue. Run `node --check app.js`; browser tests are in `tests/browser.py` and need a locally installed browser/Playwright.

Use only synthetic examples; never share bot tokens, webhooks, subscription URLs, private config, raw logs, real messages or user/server data. Do not execute live Discord actions or use production credentials. Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md). Original code/artwork remain rights-reserved and Vazirmatn fonts retain their separate OFL; see [NOTICE.md](NOTICE.md). No new license or contribution agreement is imposed here.

فارسی: سایت دموی محلی است و پوشهٔ بات‌ها فقط آرشیو عمومی قدیمی را نگهداری می‌کند. برای شروع متن، لینک، دسترس‌پذیری یا تست دموی محلی را بهبود دهید. دادهٔ واقعی سرور، پیام‌ها، توکن، کلید و تنظیمات خصوصی را ارسال نکنید و بات زنده را تغییر ندهید. گزارش امنیتی را خصوصی بفرستید.

## Review handoff / تحویل برای بازبینی
Use the existing [PR template](.github/PULL_REQUEST_TEMPLATE.md). Include the affected version or page, an exact diff, safe reproduction with synthetic data, checks actually run and known limitations. For the smallest change, use a clearly scoped commit (for example, docs: clarify preview scope); do not bundle a release, rights change or runtime action with a documentation proposal. See the [support guide](docs/preview-support.md) and [release checklist](RELEASE_CHECKLIST.md).

از قالب موجود PR استفاده کنید؛ نسخه یا صفحه، تغییر دقیق، مراحل بازتولید با دادهٔ مصنوعی، نتیجهٔ واقعی آزمون و محدودیت‌ها را بنویسید. تغییر مستندات را با انتشار، تغییر حقوق یا اجرای سرویس ترکیب نکنید.

## Reproducible feedback

Before opening a report, search existing issues and identify the exact release, operating system or host, expected behavior and actual result. Prefer a disposable example and synthetic or otherwise authorized data. Remove secrets, personal paths and identifying details. Preserve the project's license and notices; public availability alone does not grant rights to third-party materials or proprietary source. Check the [release-readiness checklist](RELEASE_CHECKLIST.md) and follow [security reporting instructions](SECURITY.md) for vulnerabilities.
