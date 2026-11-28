# الگوریتم خفاش × مسئلهٔ رژیم غذایی (Bat Algorithm × Diet Problem)

پروژهٔ درس هوش مصنوعی — حل مسئلهٔ رژیم غذایی کم‌هزینه با **الگوریتم فراابتکاری خفاش (Bat Algorithm)**، مقایسه با جواب دقیق **برنامه‌ریزی خطی (LP)**، آزمایش‌های آماری و وب‌اپ دموی تعاملی فارسی با **Next.js + FastAPI**.

> **Disclaimer:** Nutritional values in `2-core-and-experiments/data/foods.json` are approximate and prices (in thousand toman per 100 g) are fictional for educational demonstration.

---

## ساختار پروژه (۳ پوشهٔ اصلی بر اساس نقش اعضا)

```text
BAT Algorithm/
├─ Architecture.md                       # مشخصات فنی و قراردادهای کل پروژه
├─ README.md                             # راهنمای اجرا و خلاصهٔ نتایج
├─ requirements.txt                      # وابستگی‌های پایتون
├─ pyproject.toml                        # تنظیمات pytest برای هر دو بخش
│
├─ 1-slides-and-theory/                  # نفر اول و دوم: اسلایدها، متن ارائه و پرسش‌وپاسخ
│  ├─ PowerPoint/
│  ├─ Presentation Text/
│  └─ Cheat sheet and question bank/
│
├─ 2-core-and-experiments/               # نفر سوم: دیتاست، هستهٔ الگوریتم، LP، آزمایش‌ها و نمودارها
│  ├─ core/                              # config, contracts, dataset, model, bat, lp_solver, experiments, plots
│  ├─ data/                              # foods.json, scenarios.json
│  ├─ results/                           # convergence.png, boxplot.png, comparison.csv, param_sweep.csv, backup_run.json
│  ├─ tests/                             # تست‌های واحد هسته
│  └─ docs/                              # decisions.md, speaker3_presentation.md
│
└─ 3-api-and-webapp/                     # نفر چهارم: بک‌اند FastAPI و وب‌اپ Next.js
   ├─ api/                               # main.py, schemas.py, routes.py
   ├─ web/                               # Next.js App Router + Tailwind + Recharts + BKOODB.woff
   ├─ tests/                             # test_api.py
   └─ docs/                              # speaker4_presentation.md
```

---

## راه‌اندازی و اجرا (Setup & Run)

### ۱. اجرای تست‌ها و اسکریپت‌های هسته (از ریشهٔ پروژه)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# اجرای تمام تست‌ها (هسته + API — ۲۷ تست)
pytest -v

# چاپ جدول داده‌ها، حل LP مرجع و بازتولید نمودارهای results/
cd 2-core-and-experiments
python -m core.dataset
python -m core.lp_solver
python -m core.plots
```

### ۲. اجرای وب‌اپ دموی زنده (بک‌اند FastAPI + فرانت‌اند Next.js)
در ترمینال اول (بک‌اند روی پورت `8000`):
```bash
cd 3-api-and-webapp
../.venv/bin/uvicorn api.main:app --reload --port 8000
```

در ترمینال دوم (فرانت‌اند Next.js روی پورت `3000`):
```bash
cd 3-api-and-webapp/web
npm install
npm run dev
```
سپس آدرس `http://localhost:3000` را در مرورگر باز کنید. درخواست‌های `/api/*` از طریق `next.config.ts` به پورت `8000` پراکسی می‌شوند و فونت `BKOODB.woff` به‌صورت خودکار از `public/fonts/` بارگذاری می‌شود.

---

## پارامترهای پیشنهادی نهایی (Recommended Parameters)

| Parameter | Value | Description |
|---|---:|---|
| `n` | `40` | جمعیت خفاش‌ها |
| `T` | `500` | بیشینهٔ تعداد تکرارها |
| `f_min`, `f_max` | `0.0`, `2.0` | بازهٔ فرکانس |
| `A0` | `Uniform(1, 2)` | بلندی صدای اولیه |
| `r0` | `Uniform(0, 1)` | نرخ پالس اولیه |
| `alpha`, `gamma` | `0.9`, `0.9` | ضرایب کاهش `A` و افزایش `r` |
| `lam` | `50.0` | ضریب جریمهٔ مربعی قیدها |
| `local_scale` | `0.1` | مقیاس گام جستجوی محلی |
| `seed` | `42` | بذر تولید اعداد تصادفی برای تکرارپذیری |

---

## خلاصهٔ نتایج (Verified Results)

| Metric | BA (Single `seed=42`) | BA (30 Runs: `seed=42..71`) | LP Exact (`linprog`) |
|---|---:|---:|---:|
| **Daily Cost** (thousand toman) | `87.3196` | `87.4441 ± 0.1676` (`87.2943`–`87.8127`) | `87.2636` |
| **Gap vs. LP** | `0.0642%` | `0.2068%` (mean) | `0.0%` |
| **Energy** (kcal, `[1800, 2200]`) | `1800.33` | — | `1800.00` |
| **Protein** (g, `>= 70`) | `70.07` | — | `70.00` |
| **Feasible Rate** | `100%` | `100%` (`1.0000`) | `100%` |
| **Mean Convergence Iter** | — | `173.07` | — |
