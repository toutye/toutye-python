"""Send a real WhatsApp text and wait until it is delivered.

    TOUTYE_API_KEY=... TOUTYE_TO=+2250700000000 python examples/send.py

Optional: TOUTYE_BASE_URL (https://api.staging.toutye.com for staging), TOUTYE_FROM (the id of
your number that sends; by default your first connected number), TOUTYE_TEXT.
"""

import os
import time

from toutye import Toutye, ToutyeError

client = Toutye(base_url=os.environ.get("TOUTYE_BASE_URL"))
to = os.environ["TOUTYE_TO"]
from_ = os.environ.get("TOUTYE_FROM") or next(
    n["id"] for n in client.numbers.list()["data"] if n["status"] == "connected" and not n["paused"]
)

try:
    sent = client.messages.send(from_=from_, to=to, type="text", text={"body": os.environ.get("TOUTYE_TEXT", "Hello from Toutye")})
    print(f"sent {sent['id']}: {sent['status']}")
    status = sent["status"]
    for _ in range(60):
        if status in ("delivered", "read", "failed", "cancelled"):
            break
        time.sleep(2)
        m = client.messages.get(sent["id"])
        if m["status"] != status:
            err = m["error"]
            print(f"{m['id']}: {m['status']}" + (f" ({err['code']}: {err['message']})" if err else ""))
        status = m["status"]
    print(f"final {sent['id']}: {status}")
except ToutyeError as e:
    print(f"{type(e).__name__} {e.status} {e.code}: {e.message}")
    raise
