from rabbit import config, net


def token_info(contract):
    data = net.get_json(f"{config.DEX_BASE}/tokens/{contract}")
    pairs = [p for p in (data.get("pairs") or []) if p.get("chainId") == config.NETWORK]
    if not pairs:
        return None
    pair = max(pairs, key=lambda p: (p.get("liquidity") or {}).get("usd") or 0)
    socials = {s.get("type") for s in (pair.get("info") or {}).get("socials") or []}
    h1 = (pair.get("txns") or {}).get("h1") or {}
    return {
        "socials": socials,
        "buys_h1": h1.get("buys") or 0,
        "sells_h1": h1.get("sells") or 0,
    }
