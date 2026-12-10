import sys
from datetime import datetime, timezone

from rabbit import config, discord, geckoterminal, net, outcome, store

LIST_LIMIT = 15


def parse_ts(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()


def settle(row, now_ts):
    entry_ts = parse_ts(row["Timestamp"])
    window_end = entry_ts + config.TRACK_WINDOW_H * 3600
    if now_ts < window_end:
        return False
    candles = geckoterminal.ohlcv(
        row["Pool"], "minute", config.TRACK_CANDLE_MINUTES, 288, before=window_end
    )
    result = outcome.evaluate(float(row["Entry_Price"]), entry_ts, candles)
    if result is None:
        raise net.ApiError(f"no candles for {row['Ticker']} {row['Pool']}")
    row.update(result)
    return True


def summary_embed(settled, pending, errors, rows):
    counts = {}
    for row in settled:
        counts[row["Outcome"]] = counts.get(row["Outcome"], 0) + 1
    lines = [
        f"{r['Ticker']}: {r['Outcome']} peak {r['24h_Peak_Gain_%']}% "
        f"dd {r['24h_Max_Drawdown_%']}% {r['Time_to_Peak_vs_Stop']}"
        for r in settled[:LIST_LIMIT]
    ]
    if len(settled) > LIST_LIMIT:
        lines.append(f"+{len(settled) - LIST_LIMIT} more in the file")
    fields = [
        (config.OUTCOME_HIT, counts.get(config.OUTCOME_HIT, 0)),
        (config.OUTCOME_STOP, counts.get(config.OUTCOME_STOP, 0)),
        (config.OUTCOME_OPEN, counts.get(config.OUTCOME_OPEN, 0)),
        ("Still PENDING", pending),
        ("Errors", errors),
        ("Total logged", len(rows)),
    ]
    return discord.embed("Daily outcome report", "\n".join(lines) or "No entry settled today.", fields, discord.COLOR_REPORT)


def run(now=None):
    now = now or datetime.now(timezone.utc)
    rows = store.read_rows()
    settled, errors, pending = [], 0, 0
    for row in rows:
        if row["Outcome"] != config.OUTCOME_PENDING:
            continue
        try:
            done = settle(row, now.timestamp())
        except net.ApiError as err:
            errors += 1
            print(f"skip {row['Ticker']} {row['Contract']}: {err}", file=sys.stderr)
            continue
        if done:
            settled.append(row)
        else:
            pending += 1
    store.write_rows(rows)
    discord.send_embed_with_file(
        summary_embed(settled, pending, errors, rows), config.LOG_PATH, "trade_log.csv"
    )
    return {"settled": len(settled), "pending": pending, "errors": errors}


if __name__ == "__main__":
    result = run()
    print(f"track done: {result}")
    sys.exit(1 if result["errors"] else 0)
