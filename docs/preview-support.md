# Static showcase support / راهنمای سایت معرفی

**Scope:** web-v0.1.1-preview.1 is a local/static website only. The archived bot source is separately labeled bots-v0.3.2-preview.2; neither is proof of a running Discord service. See [README](../README.md) and [archive provenance](../bot-preview/IMPORT-PROVENANCE.md).

| Symptom | Safe response |
|---|---|
| Site is blank or assets missing | Check that all files are extracted together. Use the README's loopback-only server command in a local copy. |
| Need a reproducible example | Open the local showcase with ?lang=en&bot=query and synthetic examples. Record browser version, expected and actual behaviour. |
| Narration unavailable | Browser narration depends on an installed compatible local voice. No voice provider is required for the static demo. |
| Cannot reach a bot | That is outside this website's scope. Do not enable a bot, webhook, Cron or live Discord connection to troubleshoot this page. |

**Recovery boundary:** preserve the previous web archive and its checksum. For a website regression, compare an isolated copy of the previous version; do not deploy or alter archived bot bytes. The maintainer decides site rollback separately from bot deployment.

**فارسی:** سایت معرفی به دیسکورد متصل نیست و سرویس بات زنده نیست. برای بازتولید مشکل، کل فایل‌ها را در نسخهٔ محلی با دادهٔ مصنوعی بررسی کنید. نبود صدای مرورگر وابسته به صدای نصب‌شده است. برای مشکل سایت هیچ بات، وب‌هوک یا Cron فعال نکنید. نسخهٔ قبلی وب و هش آن را نگه دارید و آرشیو بات را تغییر ندهید.
