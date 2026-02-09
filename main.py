from __future__ import annotations

import io
import zipfile
from datetime import date
from pathlib import Path
from typing import Final, List

import pandas as pd
import requests


DAILY_URL: Final[str] = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref.zip"
HIST_URL: Final[str] = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"

CURRENCIES: Final[List[str]] = ["USD", "SEK", "GBP", "JPY"]
OUTPUT_FILE: Final[Path] = Path("exchange_rates.html")


def download_zip_csv(url: str) -> pd.DataFrame:
    print(f"Downloading: {url}")
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    with zipfile.ZipFile(io.BytesIO(response.content)) as z:
        csv_name = z.namelist()[0]
        print(f"CSV file inside: {csv_name}")
        with z.open(csv_name) as f:
            df = pd.read_csv(f, dtype=str)

    # first column Date if unnamed
    if df.columns[0].strip() in ("", "Unnamed: 0"):
        df = df.rename(columns={df.columns[0]: "Date"})

    df.columns = [col.strip() for col in df.columns]
    df = df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)

    return df


def extract() -> tuple[pd.DataFrame, pd.DataFrame]:
    daily_df = download_zip_csv(DAILY_URL)
    hist_df = download_zip_csv(HIST_URL)
    return daily_df, hist_df


def transform(daily_df: pd.DataFrame, hist_df: pd.DataFrame) -> pd.DataFrame:
    daily_df["Date"] = pd.to_datetime(daily_df["Date"])
    hist_df["Date"] = pd.to_datetime(hist_df["Date"])

    daily_sorted = daily_df.sort_values("Date", ascending=False)
    latest_row = daily_sorted.iloc[0]

    latest_rates = latest_row[CURRENCIES].astype(float)

    hist_selected = hist_df[CURRENCIES].astype(float)
    hist_means = hist_selected.mean(skipna=True)

    result = pd.DataFrame({
        "Currency Code": CURRENCIES,
        "Rate": latest_rates.values.round(4),
        "Mean Historical Rate": hist_means.values.round(4),
    })

    return result


def load(df: pd.DataFrame) -> None:
    """Save result as HTML"""
    html_table = df.to_html(
        index=False,
        float_format="%.4f",
        border=0,
        classes="rates-table"
    )

    today_str = date.today().strftime("%Y-%m-%d")

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>ECB Exchange Rates</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 40px;
            background-color: #f9f9f9;
        }}
        h2 {{
            text-align: center;
            color: #333;
        }}
        .rates-table {{
            margin: 25px auto;
            border-collapse: collapse;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        .rates-table th, .rates-table td {{
            padding: 12px 20px;
            text-align: right;
            border: 1px solid #ddd;
        }}
        .rates-table th {{
            background-color: #e6f0ff;
            font-weight: bold;
        }}
        .footer {{
            text-align: center;
            color: #666;
            margin-top: 30px;
            font-size: 0.9em;
        }}
    </style>
</head>
<body>
    <h2>Euro Reference Exchange Rates (ECB)</h2>
    <p style="text-align: center;">Latest daily rate (1 EUR) | Historical mean (all available data)</p>
    {html_table}
    <div class="footer">Generated on {today_str}</div>
</body>
</html>"""

    OUTPUT_FILE.write_text(html_content, encoding="utf-8")
    print(f"HTML saved : {OUTPUT_FILE.resolve()}")


def main() -> None:
    try:
        print("Starting ETL process...\n")
        daily_df, hist_df = extract()

        print("\nTransforming...")
        result_df = transform(daily_df, hist_df)

        print("\nLatest rates and means:")
        print(result_df.to_string(index=False))

        print("\nSaving...")
        load(result_df)

        print("\nSuccess! Check exchange_rates.html")
    except Exception as e:
        print(f"\nError: {e}")
        raise


if __name__ == "__main__":
    main()
