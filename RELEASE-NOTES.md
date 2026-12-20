# Discord Crew Web v0.1.1-preview.1

This preview improves the static showcase only. It does not update, connect to, or deploy Discord bots.

- Desktop: vertical channel tabs use Up/Down.
- Mobile: arrow keys follow the visible 3×2 grid in both English and Persian.
- Home/End, focus, selected tab and panel labelling stay in sync when the layout changes.

QA: the stock baseline failed the new orientation assertion. The candidate passed six offline Chromium runs (FA/EN at 320, 390 and 1440 px), including keyboard controls, all demo interactions, language persistence, local voice fallback and no external page requests. Node syntax and 20 targeted VM checks passed.

فارسی: حرکت با کلیدهای جهت در فهرست عمودی دسکتاپ و شبکهٔ موبایل اصلاح شد. روی فارسی و انگلیسی در سه عرض صفحه آزموده شد. این نسخه فقط سایت نمایش و نمونه‌های شبیه‌سازی‌شده را تغییر می‌دهد.

Amir Mirbagheri · Real Labs
