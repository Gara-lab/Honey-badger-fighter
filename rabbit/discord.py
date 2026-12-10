import json
import os
import uuid

from rabbit import net

COLOR_ALERT = 0x2ECC71
COLOR_REPORT = 0x3498DB
DESCRIPTION_LIMIT = 4000


def webhook_url():
    url = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
    if not url:
        raise RuntimeError("DISCORD_WEBHOOK_URL is not set")
    return url


def embed(title, description, fields, color):
    return {
        "title": title[:256],
        "description": description[:DESCRIPTION_LIMIT],
        "color": color,
        "fields": [
            {"name": name[:256], "value": str(value)[:1024], "inline": True}
            for name, value in fields
        ][:25],
    }


def send_embed(payload_embed):
    body = json.dumps({"embeds": [payload_embed]}).encode("utf-8")
    net.post(webhook_url(), body, "application/json")


def send_embed_with_file(payload_embed, file_path, file_name):
    boundary = uuid.uuid4().hex
    with open(file_path, "rb") as handle:
        content = handle.read()
    payload = json.dumps({"embeds": [payload_embed]}).encode("utf-8")
    parts = [
        f'--{boundary}\r\nContent-Disposition: form-data; name="payload_json"\r\n'
        "Content-Type: application/json\r\n\r\n".encode("utf-8"),
        payload,
        f'\r\n--{boundary}\r\nContent-Disposition: form-data; name="files[0]"; '
        f'filename="{file_name}"\r\nContent-Type: text/csv\r\n\r\n'.encode("utf-8"),
        content,
        f"\r\n--{boundary}--\r\n".encode("utf-8"),
    ]
    net.post(webhook_url(), b"".join(parts), f"multipart/form-data; boundary={boundary}")
