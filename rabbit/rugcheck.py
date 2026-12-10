from rabbit import config, net


def pool_accounts(report, pool):
    accounts = {pool}
    for market in report.get("markets") or []:
        accounts.update(
            market.get(key) for key in ("pubkey", "liquidityA", "liquidityB") if market.get(key)
        )
    return accounts


def check(contract, pool):
    report = net.get_json(f"{config.RUG_BASE}/tokens/{contract}/report")
    excluded = pool_accounts(report, pool)
    holders = [
        h
        for h in report.get("topHolders") or []
        if h.get("address") not in excluded and h.get("owner") not in excluded
    ]
    return {
        "mint_revoked": report.get("mintAuthority") is None,
        "freeze_revoked": report.get("freezeAuthority") is None,
        "rugged": bool(report.get("rugged")),
        "top_holder_pct": max((h.get("pct") or 0 for h in holders), default=0.0),
    }
