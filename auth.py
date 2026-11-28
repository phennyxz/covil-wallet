import json
import os
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from google_auth_oauthlib.flow import InstalledAppFlow

def login():
    config = Path(os.environ.get("COVIL_OAUTH_CONFIG", str(Path.home()/".config/covil-wallet/client_secret.json")))
    api_key = os.environ.get("COVIL_FIREBASE_API_KEY")
    if not api_key:
        raise ValueError("Configure COVIL_FIREBASE_API_KEY antes do login.")
    flow = InstalledAppFlow.from_client_secrets_file(str(config), scopes=["openid", "https://www.googleapis.com/auth/userinfo.email"], autogenerate_code_verifier=True)
    credentials = flow.run_local_server(host="127.0.0.1", port=0, timeout_seconds=180, open_browser=True)
    if not credentials.id_token:
        raise ValueError("Google não retornou ID token.")
    body = {"postBody":urlencode({"id_token":credentials.id_token,"providerId":"google.com"}),"requestUri":"http://localhost","returnSecureToken":True}
    req = Request("https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?"+urlencode({"key":api_key}), data=json.dumps(body).encode(), headers={"Content-Type":"application/json"})
    with urlopen(req, timeout=20) as response:
        return json.load(response)["idToken"]
