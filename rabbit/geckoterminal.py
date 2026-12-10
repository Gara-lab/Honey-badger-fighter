from datetime import datetime, timezone

from rabbit import config, net


def to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_time(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)


def parse_pool(item):
    attr = item["attributes"]
    base_id = item["relationships"]["base_token"]["data"]["id"]
    return {
        "pool": attr["address"],
        "contract": base_id.split("_", 1)[1],
        "ticker": attr["name"].split(" / ")[0].strip(),
        "created_at": parse_time(attr["pool_created_at"]),
        "mc": to_float(attr.get("market_cap_usd")) or to_float(attr.get("fdv_usd")),
        "liquidity": to_float(attr.get("reserve_in_usd")),
        "vol_h1": to_float((attr.get("volume_usd") or {}).get("h1")),
        "price": to_float(attr.get("base_token_price_usd")),
    }


def discover_pools():
    base = f"{config.GECKO_BASE}/networks/{config.NETWORK}"
    urls = []
    for page in range(1, config.GECKO_PAGES + 1):
        urls.append(f"{base}/trending_pools?page={page}")
        urls.append(f"{base}/pools?page={page}&sort=h24_volume_usd_desc")
    pools = {}
    for url in urls:
        for item in net.get_json(url)["data"]:
            pool = parse_pool(item)
            pools.setdefault(pool["pool"], pool)
    return list(pools.values())


def ohlcv(pool, timeframe, aggregate, limit, before=None):
    url = (
        f"{config.GECKO_BASE}/networks/{config.NETWORK}/pools/{pool}/ohlcv/{timeframe}"
        f"?aggregate={aggregate}&limit={limit}"
    )
    if before is not None:
        url += f"&before_timestamp={int(before)}"
    rows = net.get_json(url)["data"]["attributes"]["ohlcv_list"]
    return sorted(rows, key=lambda row: row[0])
