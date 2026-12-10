import sys
from datetime import datetime, timezone

from rabbit import config, dexscreener, discord, filters, geckoterminal, net, rugcheck, store


def alert_embed(pool, metrics):
    links = (
        f"[GMGN Bubble Map]({config.GMGN_URL.format(contract=pool['contract'])}) | "
        f"[X search]({config.X_SEARCH_URL.format(contract=pool['contract'])}) | "
        f"[DEX Screener]({config.DEX_URL.format(pool=pool['pool'])})"
    )
    fields = [("Price", pool["price"])] + [(k, v) for k, v in metrics.items()]
    fields.append(("Contract", pool["contract"]))
    return discord.embed(f"{pool['ticker']} - new candidate", links, fields, discord.COLOR_ALERT)


def evaluate_pool(pool):
    info = dexscreener.token_info(pool["contract"])
    if not filters.socials_pass(info):
        return None
    if not filters.safety_pass(rugcheck.check(pool["contract"], pool["pool"])):
        return None
    hourly = geckoterminal.ohlcv(pool["pool"], "hour", 1, config.ATH_CANDLE_LIMIT)
    if not hourly or not filters.consolidating(hourly):
        return None
    return filters.entry_metrics(pool, info, hourly)


def run(now=None):
    now = now or datetime.now(timezone.utc)
    seen = store.known_contracts()
    summary = {"checked": 0, "alerted": 0, "errors": 0}
    for pool in geckoterminal.discover_pools():
        if pool["contract"] in seen or not filters.pool_passes(pool, now):
            continue
        summary["checked"] += 1
        try:
            metrics = evaluate_pool(pool)
        except net.ApiError as err:
            summary["errors"] += 1
            print(f"skip {pool['ticker']} {pool['contract']}: {err}", file=sys.stderr)
            continue
        if metrics is None:
            continue
        discord.send_embed(alert_embed(pool, metrics))
        store.append_row(
            {
                "Timestamp": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "Ticker": pool["ticker"],
                "Contract": pool["contract"],
                "Pool": pool["pool"],
                "Entry_Price": pool["price"],
                "Outcome": config.OUTCOME_PENDING,
                **metrics,
            }
        )
        seen.add(pool["contract"])
        summary["alerted"] += 1
    return summary


if __name__ == "__main__":
    result = run()
    print(f"scan done: {result}")
