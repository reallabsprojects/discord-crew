# Release checklist · Discord Crew
# چک‌لیست انتشار

[Real Labs master checklist](https://github.com/reallabsprojects/reallabsprojects/blob/main/RELEASE_CHECKLIST.md) · [Current public release](https://github.com/reallabsprojects/discord-crew/releases/tag/web-v0.1.1-preview.1) · [Website](https://reallabsprojects.github.io/discord-crew/)

**Audit date / تاریخ بررسی:** 2026-12-22. **Tag:** `web-v0.1.1-preview.1`. **Main evidence snapshot:** [`f109087`](https://github.com/reallabsprojects/discord-crew/tree/f1090878478d1412bf0b1b1623c5ff6581a724cb).

**Scope / دامنه:** web-v0.1.1-preview.1 static showcase; bot-preview archival code, not an operating Discord service. / سایت معرفی و آرشیو سورس، نه بات آنلاین.

`[x]` = documented evidence at the pinned snapshot (not a blanket certification). `[ ]` = pending or not verified for the stated build; do not tick without evidence. / تایید فقط برای شواهد مشخص این نسخه؛ موارد باز باید مستند و آزموده شوند.

## Current-release record / وضعیت نسخهٔ فعلی

- [x] Release stage and exact public scope / نوع انتشار و محدوده: web-v0.1.1-preview.1 static showcase; bot-preview archival code, not an operating Discord service. / سایت معرفی و آرشیو سورس، نه بات آنلاین.
- [x] Tag and public download identity / تطبیق تگ و فایل: `web-v0.1.1-preview.1`; public release API identifies it as a prerelease. README identifies the current release; website and release page returned HTTP 200 on this audit. Review all labels again for each new build.
- [x] Recorded QA and limits / گزارش آزمون و محدودیت: 20 Node checks and six Chromium cases (FA/EN, 320/390/1440) recorded in web release. / تست وب؛ نه بات واقعی یا استقرار ۲۴ساعته.
- [ ] Clean installation/upgrade/rollback or supported portable/host startup / نصب و ارتقا و بازگردانی کامل: only the checks documented above are evidenced; complete outstanding product-specific gates below.
- [x] Direct release assets, SHA-256 manifest and downloads / پیوست ریلیز و هش: Native release assets / فایل‌های پیوست ریلیز. A checksum is not a publisher signature; see links below. Retest exact bytes and manifest before new release.
- [x] Visual evidence is scoped / تصویر و دمو: Release cover is showcase; all bot examples are simulated. / معرفی و دموی شبیه‌سازی، بدون ادعای بات زنده.
- [x] License and third-party rights are documented / حقوق و مجوز: [NOTICE](NOTICE.md); artwork rights reserved; Vazirmatn OFL and third-party terms retained; no broader OSS grant inferred.
- [x] Existing project guides and support / راهنما، مستندات و گزارش مشکل: [README](README.md), [release notes](RELEASE-NOTES.md), [archival provenance](bot-preview/IMPORT-PROVENANCE.md), [security](SECURITY.md). Issue templates exist. Creator: Amir Mirbagheri · Real Labs.
- [ ] Scan source/artifact secrets for the next release and record SHA-256/SBOM/provenance for new artifact / بررسی مجدد اسرار و فایل‌ها؛ no new build is produced by this documentation change.
- [ ] Final public verification before announcing a new release / بررسی پروفایل، صفحهٔ ریلیز، سایت، دانلود برای نسخهٔ بعدی.

## Versioned downloads / دانلود و صحت فایل

Native release assets / فایل‌های پیوست ریلیز

- [Discord-Crew-Web-v0.1.1-preview.1-SHA256SUMS.txt](https://github.com/reallabsprojects/discord-crew/releases/download/web-v0.1.1-preview.1/Discord-Crew-Web-v0.1.1-preview.1-SHA256SUMS.txt) — HTTP 200 on audit
- [Discord-Crew-Web-v0.1.1-preview.1-Source.zip](https://github.com/reallabsprojects/discord-crew/releases/download/web-v0.1.1-preview.1/Discord-Crew-Web-v0.1.1-preview.1-Source.zip) — HTTP 200 on audit

## Product-specific release gates / آزمون‌های لازم قبل از نسخهٔ بعدی

- [ ] For static site verify keyboard, responsive RTL/LTR, accessibility, offline demo, browser console and all assets. / تست وب و دسترس‌پذیری.
- [ ] For a separate bot release, ensure tokens are never committed; minimal Discord permissions, private test guild, welcome/stats/verification/alerts, reconnect and 24h uptime under actual independent hosting. / آزمون جداگانهٔ بات با حداقل مجوز و هاست مستقل.
- [ ] Verify separate archived bots preview link and checksum and keep web/source/version labels distinct; do not promote as runtime release. / تفکیک بستهٔ بات قدیمی.

## Required for every next release / الزامات هر انتشار بعدی

- [ ] Record exact tag, commit, version, supported platforms, release type, build commands, artifact names, platform/architecture, and rollback path. / ثبت نسخه، محیط و مسیر بازگردانی.
- [ ] Run automated tests and user-visible smoke; record pass/fail/skip and unsupported paths; distinguish live device/network from simulation. / ثبت نتایج واقعی.
- [ ] Verify checksums against exact downloadable bytes, verify publisher signatures if claimed, and ensure download links work. / هش و امضای واقعی.
- [ ] Update FA/EN README, About, changelog, versioned release notes, site, actual current-build image/demo and known limitations. / هماهنگی تمام مستندات و رسانه‌ها.
- [ ] Check third-party licenses, artwork/fonts, privacy/security documentation and source/asset secret scans; do not publish private data or broaden licensing. / بررسی حقوق، حریم خصوصی و امنیت.
- [ ] Confirm backup/restore where user data is held, accessibility and performance; preserve existing release tags and assets. / حفظ داده و نسخه‌های قبلی.
- [ ] Verify public links and actual release state after publishing, then announce to approved channels; track genuine feedback, issues and traffic. / بررسی پس از انتشار و بازخورد واقعی.

**Release sign-off / تأیید نهایی:** pending for the next release. A documentation audit is not a new binary release, stability claim or security certification.

## V2 evidence receipt / ثبت شواهد نسخهٔ دوم

Keep every historical record above unchanged. The next candidate must be evaluated against the [master release checklist](https://github.com/reallabsprojects/reallabsprojects/blob/main/RELEASE_CHECKLIST.md). Record PASS, PARTIAL, FAIL, UNVERIFIED or N/A with a reason, exact commit/artifact, test environment and dated evidence; an unchecked P0 (or unresolved P0 PARTIAL) blocks a release. N/A needs an explicit product-scope reason. No score overrides a blocking gate.

- [ ] G01–G04: review README/hero, About/topics/social preview, folder structure and original/third-party scope, support/examples/recovery and versioned links. / بررسی معرفی، ساختار، حقوق و مستندات.
- [ ] G05–G06: record source/build scope, actual CI/test outcomes and contribution/triage evidence; do not infer test success from a workflow file. / ثبت ساخت، تست، CI و مشارکت.
- [ ] G07–G09: record exact release/tag/asset provenance, hashes/signature as applicable, security checks, privacy, supported-platform usability/accessibility and current visual evidence. / ثبت منشأ، امضا، امنیت و تجربه کاربر.
- [ ] G10: owner approves exact candidate; verify public readback after publication, keep prior artifact and report regressions or pause promotion. / تایید مالک، بررسی پس از انتشار و بازخورد.

### Candidate-specific evidence / شواهد ویژهٔ محصول
- [ ] Record static web archive hash, local browser keyboard/RTL/asset checks and Pages deployment evidence for the exact commit; keep archived bot bytes untouched. / هش وب و آزمون مرورگر و استقرار همان کامیت؛ حفظ آرشیو.
- [ ] Any new bot release is a separate decision: verified provenance, credentials/permissions, controlled deployment, reconnect/cleanup and independent uptime evidence. / انتشار بات تصمیم و آزمون مستقل.

Receipt: candidate commit and tag; exact artifact/SHA-256; dated environment; commands/result and skips; privacy/rights/security scope; links/screenshots; rollback decision; owner sign-off. Preserve old releases and never imply that this documentation update is an app release.

فرم ثبت: کامیت و تگ، هش فایل، تاریخ و محیط، دستور و نتیجهٔ واقعی با موارد اجرا‌نشده، دامنهٔ امنیت و حقوق، لینک و شواهد تصویری، تصمیم بازگردانی و تأیید مالک. این بخش انتشار نرم‌افزار نیست.

[Support and recovery / پشتیبانی و بازگردانی](docs/preview-support.md)
