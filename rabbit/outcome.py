from rabbit import config


def evaluate(entry_price, entry_ts, candles):
    window_end = entry_ts + config.TRACK_WINDOW_H * 3600
    step = config.TRACK_CANDLE_MINUTES * 60
    stop = entry_price * (1 - config.STOP_PCT / 100)
    target = entry_price * config.TARGET_MULT
    seen = [c for c in candles if entry_ts - step < c[0] < window_end]
    if not seen:
        return None
    peak = max(seen, key=lambda c: c[2])
    trough = min(seen, key=lambda c: c[3])
    first_stop = next((c for c in seen if c[3] <= stop), None)
    first_hit = next((c for c in seen if c[2] >= target), None)
    if first_stop and (not first_hit or first_stop[0] <= first_hit[0]):
        outcome = config.OUTCOME_STOP
    elif first_hit:
        outcome = config.OUTCOME_HIT
    else:
        outcome = config.OUTCOME_OPEN
    stop_text = "NONE" if not first_stop else f"{max(first_stop[0] - entry_ts, 0) / 3600:.1f}H"
    peak_text = f"{max(peak[0] - entry_ts, 0) / 3600:.1f}H"
    return {
        "Outcome": outcome,
        "24h_Peak_Gain_%": round((peak[2] / entry_price - 1) * 100, 2),
        "24h_Max_Drawdown_%": round((trough[3] / entry_price - 1) * 100, 2),
        "Time_to_Peak_vs_Stop": f"PEAK_{peak_text}|STOP_{stop_text}",
    }
