# Real Labs Discord Crew | Source preview
**Amir Mirbagheri · Real Labs**

[Real Labs · Discord Crew](https://reallabsprojects.github.io/discord-crew/) · [Real Labs GitHub](https://github.com/reallabsprojects)

This source preview is not a hosted bot service or a promise of availability. No open-source license is granted in this preview. It does not contain any live settings, credentials, data, or artwork.

| Bot | Scope |
| --- | --- |
| Orbit | Configurable language-aware welcome flow. |
| Pulse | Aggregate server statistics; optional participation-based ranks. |
| Signal / Scout | Allowlisted RSS previews and optional GitHub project digest. Scout is part of Signal, not a separate app. |
| Patch | Bounded GitHub release preview; guarded transport only with explicit private destination configuration. |
| Query | Private questions answered using a local Ollama model; no remote fallback. |
| Tempo | Optional approved audio playback in an authorized voice channel. Off until suitable infrastructure and live QA are available. |

Use Python 3.12. Run `sh check-offline.sh` to validate the source. For local setup, create a virtual environment and install the relevant requirements; copy `config.example.json` to a non-tracked `config.json` and provide only the corresponding app token via local or host secrets. Run `python bot.py MODE --config config.json` for `welcome`, `rank`, `news`, or `music` after reviewing the defaults. Use a disposable Discord server and never grant Administrator or use a production token for testing. Patch is not a configured deployment; review `PATCH-CONFIG-EXAMPLE.txt` before using its adapter. Query setup is in its own folder.

## فارسی
سورس پیش‌نمایش بات‌های ریل لبز، ساختهٔ امیر میرباقری. اوربیت برای خوش‌آمدگویی، پالس برای آمار و رتبه، سیگنال و اسکات برای خبر و معرفی پروژه، پچ برای پیش‌نمایش اعلان انتشار، کوئری برای پرسش خصوصی با مدل محلی و تمپو برای پخش صوتی کنترل‌شده است. سرویس عمومی یا پایداری ۲۴ساعته در این نسخه عرضه نمی‌شود.
