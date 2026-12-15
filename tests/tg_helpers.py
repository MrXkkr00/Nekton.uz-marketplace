import hashlib
import hmac
import json
import time
from urllib.parse import urlencode

TOKEN = "123456:TEST-token"


def sign_webapp(user: dict, token: str = TOKEN, auth_date: int | None = None, **extra) -> str:
    fields = {"auth_date": str(auth_date or int(time.time())), "query_id": "AAE", "user": json.dumps(user), **extra}
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", token.encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
    return urlencode(fields)


def sign_widget(data: dict, token: str = TOKEN, auth_date: int | None = None) -> dict:
    fields = {k: str(v) for k, v in data.items()}
    fields["auth_date"] = str(auth_date or int(time.time()))
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hashlib.sha256(token.encode()).digest()
    fields["hash"] = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
    return fields
