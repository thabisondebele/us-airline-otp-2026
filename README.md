# U.S. Airline On-Time Performance & Delay Analysis (Jan–Oct 2026)

An interactive editorial data visualization dashboard and Python data pipeline analyzing **5,922,035** domestic U.S. flights across 10 months of **U.S. Bureau of Transportation Statistics (BTS)** Reporting Carrier On-Time Performance data.

- **Live Dashboard:** [https://thabisondebele.github.io/us-airline-otp-2026/](https://thabisondebele.github.io/us-airline-otp-2026/)
- **Data Source:** U.S. BTS TranStats — *Reporting Carrier On-Time Performance* (January–October 2026)
- **Author:** Thabiso Ndebele

---

## Project Overview

Raw BTS monthly CSVs are 150–250 MB each (~2 GB across 10 months), which is far too large to load directly in a browser or commit to GitHub. To make the data fast, explorable, and web-ready, I built a two-part workflow:

1. **Automated Python Aggregation Pipeline (`scripts/build_otp_data.py`)** — Cleans, concatenates, and aggregates all 10 monthly CSVs (`5,922,035` flights) into a compact, structured JSON file (`data/processed/bts_otp_2026.json`).
2. **Interactive Vanilla SVG Dashboard (`index.html`)** — Renders 10 responsive, accessible visualizations with zero external charting libraries, complete with live filtering, keyboard navigation, CSV export, and 7 WCAG 2.2 AA colour themes.

---

## What I Built & Analyzed

| Section | Visualization | What It Shows |
| :--- | :--- | :--- |
| **01 — Overview** | Unit Matrix Chart | Scaled grid (1 square ≈ 14,400 domestic flights) grouped by **Carrier**, **Delay Status** (On-Time, Minor 15–45m, Major >45m, Cancelled/Diverted), and **Origin Hub** |
| **02 — Delay Causes** | 100% Stacked Bar & Table | Proportional share of total delay minutes across the 5 BTS causes: **Late Aircraft**, **Carrier**, **NAS / ATC**, **Weather**, and **Security** |
| **03 — Block Times** | Animated Dumbbell Chart | Scheduled (`CRSElapsedTime`) vs. actual (`ActualElapsedTime`) block time in minutes across the top 8 domestic trunk routes |
| **04 — Punctuality Split** | Rotated-Numeral KPI Bars | Regional hub breakdown comparing On-Time (`<=15 min`), Delayed (`>15 min`), and Cancelled/Diverted flights |
| **05 — OTP Trend** | Scroll-Drawn Timeline | 10-month On-Time Arrival % trajectory (January–October 2026) paired with interactive operational disruption milestones |
| **06 — Average Monthly Delay Minutes by Year** | Scrollytelling Stacked Columns | 2019–2025 historical annual averages with 2026e estimate, toggleable series chips (Late Aircraft, Carrier, NAS / ATC, Weather), and Absolute vs. Share-of-Total modes |
| **07 — Delay Heatmap** | Matrix Heatmap | Average arrival delay minutes by **departure time block** (`05:00`–`05:00`) × **day of week** + weekly average, with sorting and a threshold slider |
| **08 — Haul & SLA** | Waffle & Likert Bars | Flight outcome split per 100 departures by haul length and operational SLA sentiment distribution |
| **09 — Propagation** | Scatter Plot & Live OLS | Departure delay vs. arrival delay across 30 sampled flights with real-time OLS regression slope and $R^2$ recalculation |
| **10 — Hub Index** | Searchable Table & CSV Export | Top 16 U.S. hubs with inline bar meters (OTP %, Avg Delay, Cancellations), sparklines, live search/filter, and one-click CSV download |

---

## Tech Stack

- **Data Engineering:** Python, `pandas`, `numpy`, `pathlib`, `calendar`, `json`
- **Frontend & Visualization:** Semantic HTML5, CSS Custom Properties, Vanilla JavaScript, Responsive Inline SVG
- **Accessibility:** WCAG 2.2 AA contrast across 7 themes, ARIA live regions, keyboard shortcuts (`J`/`K`, `0`–`9`, `G`, `Esc`), and expandable HTML data tables for every chart
- **Hosting:** GitHub Pages

---

## Repository Structure

```text
us-airline-otp-2026/
├── data/
│   ├── raw/                     # Ignored via .gitignore (bts_otp_2026-01.csv ... bts_otp_2026-10.csv)
│   └── processed/
│       └── bts_otp_2026.json    # Compact aggregated output powering the dashboard
├── scripts/
│   └── build_otp_data.py        # Multi-month Python aggregation pipeline
├── index.html                   # Complete interactive dashboard
├── .gitignore
└── README.md
```

---

## How to Reproduce Locally

1. **Clone the repository**
   ```bash
   git clone [https://github.com/thabisondebele/us-airline-otp-2026.git](https://github.com/thabisondebele/us-airline-otp-2026.git)
   cd us-airline-otp-2026
   ```

2. **Download the raw data**
   - Grab monthly pre-zipped CSVs from [BTS TranStats](https://www.transtats.bts.gov/PREZIP/) (Jan–Oct 2026; Nov–Dec 2026 are pending BTS's 2–3 month reporting lag).
   - Extract and rename them in ISO format inside `data/raw/` (`bts_otp_2026-01.csv`, `bts_otp_2026-02.csv`, ..., `bts_otp_2026-10.csv`).

3. **Run the aggregation script**
   ```bash
   python scripts/build_otp_data.py
   ```
   This outputs `data/processed/bts_otp_2026.json` automatically for whichever monthly files are present in `data/raw/`.

4. **Open the dashboard**
   - Open `index.html` directly in any browser (or serve it locally via VS Code Live Server / Vite).

---

## Data Notes

- Raw monthly BTS CSVs are excluded via `.gitignore` because individual files exceed GitHub's 100 MB limit.
- **October 2026 snapshot check:** 623,037 flights · 80.6% OTP (`<=15 min`) · 67.0 min average delay across late arrivals (`>=15 min`).

---

## Credits & Attribution

- **Data Source:** [U.S. Bureau of Transportation Statistics (BTS) TranStats](https://www.transtats.bts.gov/PREZIP/)
- **UI Template Inspiration:** Adapted from the [Google AI Studio Interactive Data Dashboard](https://aistudio.google.com/apps/bundled/interactive-data-dashboard) template, customized with real BTS data, editorial storytelling, visual fixes, and WCAG 2.2 AA theming.