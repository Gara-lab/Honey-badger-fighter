import json
import sys
import time
import urllib.error
import urllib.request

from rabbit import config

RETRY_CODES = (429, 500, 502, 503, 504)


class ApiError(Exception):
    pass


def open_request(req):
    return urllib.request.urlopen(req, timeout=config.HTTP_TIMEOUT_S)


def send(req):
    last = None
    for attempt in range(config.HTTP_RETRIES):
        try:
            with open_request(req) as resp:
                return resp.read()
        except urllib.error.HTTPError as err:
            last = err
            if err.code not in RETRY_CODES:
                break
        except (urllib.error.URLError, TimeoutError) as err:
            last = err
        print(f"retry {attempt + 1} {req.full_url}: {last}", file=sys.stderr)
        time.sleep(config.RETRY_SLEEP_S * (attempt + 1))
    raise ApiError(f"{req.get_method()} {req.full_url} failed: {last}")


def get_json(url):
    req = urllib.request.Request(
        url, headers={"Accept": "application/json", "User-Agent": "rabbit-fighter/1"}
    )
    body = send(req)
    try:
        return json.loads(body.decode("utf-8"))
    except ValueError as err:
        raise ApiError(f"GET {url} returned invalid JSON: {err}")


def post(url, body, content_type):
    req = urllib.request.Request(
        url,
        data=body,
        method="POST",
        headers={"Content-Type": content_type, "User-Agent": "rabbit-fighter/1"},
    )
    return send(req)
