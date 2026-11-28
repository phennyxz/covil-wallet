import base64
import hashlib
import json
from urllib.request import Request, build_opener, HTTPRedirectHandler
from cryptography.hazmat.primitives import serialization

BASE = "https://covilca--covil-ca.us-east4.hosted.app"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def call(path, token, body=None):
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    req = Request(BASE + path, data=None if body is None else json.dumps(body).encode(), headers=headers)
    with build_opener(NoRedirect()).open(req, timeout=20) as response:
        return json.loads(response.read(65536))

def bind(key, token):
    raw = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    public = b64(raw)
    kid = "ed25519-sha256:" + hashlib.sha256(raw).hexdigest()
    subject = call("/v1/identities", token, {"kind":"individual"})["identity"]["id"]
    c = call("/v1/key-challenges", token, {"publicKey":public})["challenge"]
    fields = [c["challengeId"], subject, kid, c["nonce"], c["expiresAt"]]
    message = "\n".join(["COVIL-CA-KEY-BINDING-v1", *fields])
    if any("\n" in f or "\r" in f for f in fields) or c["subjectId"] != subject or c["keyId"] != kid or c["publicKey"] != public or c["message"] != message:
        raise ValueError("Desafio incompatível")
    call("/v1/keys", token, {"challengeId":c["challengeId"],"signature":b64(key.sign(message.encode("utf-8")))})
    result = call("/v1/keys/" + kid, token)
    if result["key"]["id"] != kid or result["key"]["publicKey"] != public or result["identity"]["id"] != subject:
        raise ValueError("Registro incompatível")
    return result
