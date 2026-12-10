import csv
import os

from rabbit import config

COLUMNS = [
    "Timestamp",
    "Ticker",
    "Contract",
    "Pool",
    "Entry_Price",
    "Entry_MC",
    "Liquidity_to_MC_Ratio",
    "1h_Buy_Sell_Ratio",
    "1h_Vol_to_Liq_Turnover",
    "Pct_Below_ATH",
    "Outcome",
    "24h_Peak_Gain_%",
    "24h_Max_Drawdown_%",
    "Time_to_Peak_vs_Stop",
]


def read_rows(path=None):
    path = path or config.LOG_PATH
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_rows(rows, path=None):
    path = path or config.LOG_PATH
    tmp = path + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({col: row.get(col, "") for col in COLUMNS})
    os.replace(tmp, path)


def append_row(row, path=None):
    rows = read_rows(path)
    rows.append(row)
    write_rows(rows, path)


def known_contracts(path=None):
    return {row["Contract"] for row in read_rows(path)}
