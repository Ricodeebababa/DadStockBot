class SchwabOAuth:
    def run(self):
        print("SchwabOAuth is working.")

import requests
import webbrowser
import json
from urllib.parse import urlencode

client_id = "prod-hollygattungmecom-48c313d7-10f2-49f7-b3d7-98a9b954bd41"
redirect_uri = "https://0c552fe17fb6.ngrok-free.app"

def authorize_app():
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect_uri,
    }
    auth_url = f"https://api.schwabapi.com/oauth2/authorize?{urlencode(params)}"
    webbrowser.open(auth_url)
    print("Paste the code from the redirected URL:")
    return input("Code: ").strip()

def get_token(auth_code):
    token_url = "https://api.schwabapi.com/oauth2/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "grant_type": "authorization_code",
        "code": auth_code,
        "client_id": client_id,
        "redirect_uri": redirect_uri,
    }
    response = requests.post(token_url, headers=headers, data=data)
    token_data = response.json()
    with open("token.json", "w") as f:
        json.dump(token_data, f, indent=2)
    print("Token saved to token.json")
    return token_data

