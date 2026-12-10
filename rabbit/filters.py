from rabbit import config


def age_hours(created_at, now):
    return (now - created_at).total_seconds() / 3600


def pool_passes(pool, now):
    if pool["mc"] is None or pool["liquidity"] is None or not pool["price"]:
        return False
    age = age_hours(pool["created_at"], now)
    return (
        config.AGE_MIN_H <= age <= config.AGE_MAX_H
        and config.MC_MIN_USD <= pool["mc"] <= config.MC_MAX_USD
    )


def socials_pass(info):
    return info is not None and bool(info["socials"] & set(config.REQUIRED_SOCIALS))


def safety_pass(rug):
    return (
        rug["mint_revoked"]
        and rug["freeze_revoked"]
        and not rug["rugged"]
        and rug["top_holder_pct"] < config.MAX_TOP_HOLDER_PCT
    )


def consolidating(hourly):
    recent = hourly[-config.CONSOLIDATION_HOURS :]
    if len(recent) < config.CONSOLIDATION_HOURS:
        return False
    lows = [row[3] for row in recent]
    top = max(lows)
    return top > 0 and (top - min(lows)) / top * 100 <= config.CONSOLIDATION_MAX_RANGE_PCT


def pct_below_ath(hourly, price):
    ath = max(row[2] for row in hourly)
    if ath <= 0:
        return 0.0
    return max(0.0, (ath - price) / ath * 100)


def entry_metrics(pool, info, hourly):
    liquidity = pool["liquidity"]
    return {
        "Entry_MC": round(pool["mc"], 2),
        "Liquidity_to_MC_Ratio": round(liquidity / pool["mc"], 4),
        "1h_Buy_Sell_Ratio": round(info["buys_h1"] / max(info["sells_h1"], 1), 4),
        "1h_Vol_to_Liq_Turnover": round((pool["vol_h1"] or 0) / liquidity, 4) if liquidity else 0.0,
        "Pct_Below_ATH": round(pct_below_ath(hourly, pool["price"]), 2),
    }
