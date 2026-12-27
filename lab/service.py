"""Lab source process: a small service that keeps generated customer records in memory."""

import json
import secrets
import time

records = [
    {"id": n, "name": "cust-" + secrets.token_hex(6), "token": "tok_" + secrets.token_hex(16)}
    for n in range(4000)
]
body = json.dumps(records)
while True:
    time.sleep(5)
    body = json.dumps(records)
