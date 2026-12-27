"""Lab control: same libraries as service.py, its own data, never copied."""

import json
import secrets
import time

records = [
    {"id": n, "name": "other-" + secrets.token_hex(6), "token": "oth_" + secrets.token_hex(16)}
    for n in range(4000)
]
body = json.dumps(records)
while True:
    time.sleep(5)
    body = json.dumps(records)
