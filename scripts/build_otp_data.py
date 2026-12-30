import calendar
import json
from pathlib import Path
import numpy as np
import pandas as pd

BASE_DIR = Path(r"C:\Users\The Crown\Desktop\portfolio_projects\us-airline-otp-2026")
RAW_DIR = BASE_DIR / "data" / "raw"  # change to BASE_DIR / "date--raw" if named literally
OUT_PATH = BASE_DIR / "data" / "processed" / "bts_otp_2026.json"
OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

csv_files = sorted(RAW_DIR.glob("bts_otp_*.csv"))
if not csv_files:
    raise FileNotFoundError(f"No bts_otp_YYYY-MM.csv files found in {RAW_DIR}")

frames = []
loaded_months = []

for csv_path in csv_files:
    # Extract YYYY-MM from bts_otp_2026-01.csv
    period = csv_path.stem.replace("bts_otp_", "")
    year, month_num = period.split("-")
    month_name = calendar.month_name[int(month_num)]

    print(f"Loading {csv_path.name} ({month_name} {year})...")
    part = pd.read_csv(csv_path, low_memory=False)
    part["MonthName"] = month_name
    frames.append(part)
    loaded_months.append(month_name)

df = pd.concat(frames, ignore_index=True)
total_flights = len(df)
print(f"\nCombined {len(loaded_months)} month(s): {', '.join(loaded_months)} ({total_flights:,} flights)")

num_cols = [
    "DepDelay", "ArrDelay", "ArrDelayMinutes",
    "CRSElapsedTime", "ActualElapsedTime",
    "CarrierDelay", "WeatherDelay", "NASDelay",
    "SecurityDelay", "LateAircraftDelay",
    "Cancelled", "Diverted", "CRSDepTime", "DayOfWeek",
]
for col in num_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

# --- Hero KPIs ---
completed = df[(df["Cancelled"] == 0) & (df["Diverted"] == 0)]
on_time_count = int((completed["ArrDelay"] <= 15).sum())
otp_pct = round((on_time_count / len(completed)) * 100, 1)
avg_late_min = round(completed.loc[completed["ArrDelay"] >= 15, "ArrDelay"].mean(), 1)

# --- Monthly OTP Trend (for Section 05 Timeline) ---
monthly_trend = []
for month in loaded_months:
    sub = completed[completed["MonthName"] == month]
    if len(sub) > 0:
        monthly_trend.append({
            "month": month,
            "flights": int(len(df[df["MonthName"] == month])),
            "otpPct": round((sub["ArrDelay"] <= 15).mean() * 100, 1),
            "avgLateMin": round(sub.loc[sub["ArrDelay"] >= 15, "ArrDelay"].mean(), 1),
        })

# --- Section 01: Unit Matrix (412 sampled flights scaled proportionally) ---
def scale_to_412(series):
    counts = series.value_counts()
    shares = counts / counts.sum() * 412
    rounded = np.floor(shares).astype(int)
    diff = 412 - int(rounded.sum())
    if diff > 0:
        remainders = (shares - rounded).sort_values(ascending=False)
        for k in remainders.index[:diff]:
            rounded[k] += 1
    return [{"name": str(k), "count": int(v)} for k, v in rounded.items()]

def status_label(row):
    if row["Cancelled"] == 1 or row["Diverted"] == 1:
        return "Cancelled / Diverted"
    if row["ArrDelay"] <= 15:
        return "On-Time (<=15m)"
    if row["ArrDelay"] <= 45:
        return "Minor Delay (15-45m)"
    return "Major Delay (>45m)"

carrier_map = {
    "DL": "Delta Air Lines (DL)",
    "AA": "American Airlines (AA)",
    "UA": "United Airlines (UA)",
    "WN": "Southwest Airlines (WN)",
    "AS": "Alaska Airlines (AS)",
    "B6": "JetBlue Airways (B6)",
    "NK": "Spirit Airlines (NK)",
    "F9": "Frontier Airlines (F9)",
    "OO": "SkyWest Airlines (OO)",
}
top_carriers = df["Reporting_Airline"].value_counts().head(6).index
df_top_c = df[df["Reporting_Airline"].isin(top_carriers)].copy()
df_top_c["CarrierName"] = df_top_c["Reporting_Airline"].map(carrier_map).fillna(df_top_c["Reporting_Airline"])

top_hubs = df["Origin"].value_counts().head(4).index
df_top_h = df[df["Origin"].isin(top_hubs)]

hero_matrix = {
    "total": 412,
    "carrier": scale_to_412(df_top_c["CarrierName"]),
    "status": scale_to_412(df.apply(status_label, axis=1)),
    "hub": scale_to_412(df_top_h["Origin"]),
}

# --- Section 02: Delay Causes ---
causes = {
    "Late Aircraft": float(df["LateAircraftDelay"].sum()),
    "Carrier": float(df["CarrierDelay"].sum()),
    "NAS / ATC": float(df["NASDelay"].sum()),
    "Weather": float(df["WeatherDelay"].sum()),
    "Security": float(df["SecurityDelay"].sum()),
}
grand_total = sum(causes.values()) or 1
cause_shares = {k: round((v / grand_total) * 100) for k, v in causes.items()}

# --- Section 03: Dumbbell Chart (Top 8 Routes) ---
route_df = completed.assign(Route=completed["Origin"] + " -> " + completed["Dest"])
top_routes = route_df["Route"].value_counts().head(8).index
dumbbell = []
for route, grp in route_df[route_df["Route"].isin(top_routes)].groupby("Route"):
    dumbbell.append({
        "item": route,
        "scheduled": int(round(grp["CRSElapsedTime"].mean())),
        "actual": int(round(grp["ActualElapsedTime"].mean())),
    })
dumbbell = sorted(dumbbell, key=lambda x: x["actual"], reverse=True)

# --- Section 07: Heatmap ---
df["DepHour"] = (df["CRSDepTime"] // 100).astype(int)
bins = [-1, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24]
labels = [
    "05:00-07:00", "07:00-09:00", "09:00-11:00", "11:00-13:00", "13:00-15:00",
    "15:00-17:00", "17:00-19:00", "19:00-21:00", "21:00-23:00", "23:00-05:00",
]
df["TimeBlock"] = pd.cut(df["DepHour"], bins=bins, labels=labels)
hm = (
    df.pivot_table(
        index="TimeBlock",
        columns="DayOfWeek",
        values="ArrDelayMinutes",
        aggfunc="mean",
        observed=False,
    )
    .fillna(0)
)
heatmap_rows = []
for block in labels:
    if block in hm.index:
        vals = [int(round(hm.loc[block, d])) if d in hm.columns else 0 for d in range(1, 8)]
        vals.append(int(round(sum(vals) / 7)))
        heatmap_rows.append({"sector": block, "vals": vals})

# --- Section 09: Scatter Sample (30 flights) ---
scat_pool = completed[
    (completed["Reporting_Airline"].isin(["DL", "AA", "UA", "WN", "B6"]))
    & (completed["DepDelay"].between(0, 120))
    & (completed["ArrDelay"].between(-15, 130))
]
scatter_sample = []
for carrier, grp in scat_pool.groupby("Reporting_Airline"):
    sub = grp.sample(min(6, len(grp)), random_state=42)
    for _, r in sub.iterrows():
        scatter_sample.append({
            "carrier": carrier,
            "depDelay": int(round(r["DepDelay"])),
            "arrDelay": int(round(r["ArrDelay"])),
        })

# --- Section 10: Top 16 Hubs Table ---
top_16_hubs = df["Origin"].value_counts().head(16).index
hubs_table = []
for hub in top_16_hubs:
    sub = df[df["Origin"] == hub]
    sub_comp = sub[(sub["Cancelled"] == 0) & (sub["Diverted"] == 0)]
    hubs_table.append({
        "airport": hub,
        "flights": int(len(sub)),
        "otpPct": round((sub_comp["ArrDelay"] <= 15).mean() * 100, 1) if len(sub_comp) else 0.0,
        "avgDelayMin": round(sub_comp["ArrDelayMinutes"].mean(), 1) if len(sub_comp) else 0.0,
        "cancelPct": round((sub["Cancelled"].mean()) * 100, 1),
    })

output = {
    "period": f"{loaded_months[0]}–{loaded_months[-1]} 2026" if len(loaded_months) > 1 else f"{loaded_months[0]} 2026",
    "monthsIncluded": loaded_months,
    "totalFlights": int(total_flights),
    "otpPct": otp_pct,
    "avgLateMin": avg_late_min,
    "monthlyTrend": monthly_trend,
    "heroMatrix": hero_matrix,
    "delayCauseSharesPct": cause_shares,
    "delayCauseMinutes": {k: int(round(v)) for k, v in causes.items()},
    "dumbbellRoutes": dumbbell,
    "heatmapCols": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun", "Week Avg"],
    "heatmapRows": heatmap_rows,
    "scatterDeals": scatter_sample,
    "hubsTable": hubs_table,
}

with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(output, f, indent=2)

print(f"Saved {OUT_PATH} successfully!")
print(f"Total flights: {total_flights:,} | OTP: {otp_pct}% | Avg late delay: {avg_late_min} min")