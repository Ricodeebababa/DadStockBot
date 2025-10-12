import os
import json
import time
import requests
import webbrowser
from urllib.parse import urlencode
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Environment variables from your .env file
CLIENT_ID = os.getenv("SCHWAB_CLIENT_ID")
REDIRECT_URI = os.getenv("SCHWAB_REDIRECT_URI")
TOKEN_FILE = "token.json"

class SchwabSession:
    BASE_AUTH_URL = "https://api.schwabapi.com/v1/oauth"
    TOKEN_URL = f"{BASE_AUTH_URL}/token"
    AUTH_URL = f"{BASE_AUTH_URL}/authorize"

    def __init__(self):
        self.token = None
        self.load_token()

    def load_token(self):
        """Load existing token if available"""
        if os.path.exists(TOKEN_FILE):
            with open(TOKEN_FILE, "r") as f:
                self.token = json.load(f)
        else:
            self.token = None

    def save_token(self):
        """Save current token to disk"""
        with open(TOKEN_FILE, "w") as f:
            json.dump(self.token, f, indent=2)

    def is_token_expired(self):
        """Return True if the token is missing or expired"""
        if not self.token or "expires_at" not in self.token:
            return True
        return time.time() > self.token["expires_at"]

    def authorize(self):
        """Manual OAuth flow (run once to get your first token)"""
        params = {
            "client_id": CLIENT_ID,
            "response_type": "code",
            "redirect_uri": REDIRECT_URI,
        }
        url = f"{self.AUTH_URL}?{urlencode(params)}"
        webbrowser.open(url)
        print("\n🔑 Paste the 'code' value from the redirected URL:")
        code = input("Auth code: ").strip()
        return self.request_token(code)

    def request_token(self, auth_code):
        """Exchange authorization code for tokens"""
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "authorization_code",
            "code": auth_code,
            "client_id": CLIENT_ID,
            "redirect_uri": REDIRECT_URI,
        }
        r = requests.post(self.TOKEN_URL, headers=headers, data=data)
        r.raise_for_status()
        token_data = r.json()

        # Add expiration timestamp
        token_data["expires_at"] = time.time() + token_data.get("expires_in", 1800)
        self.token = token_data
        self.save_token()
        print("✅ Token saved to token.json")
        return token_data

    def refresh_token(self):
        """Use the refresh token to get a new access token"""
        if not self.token or "refresh_token" not in self.token:
            print("⚠️ No refresh token found. Run authorize() again.")
            return self.authorize()

        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "refresh_token",
            "refresh_token": self.token["refresh_token"],
            "client_id": CLIENT_ID,
        }
        r = requests.post(self.TOKEN_URL, headers=headers, data=data)
        r.raise_for_status()
        refreshed = r.json()

        # Preserve the refresh token if Schwab omits it in refresh response
        if "refresh_token" not in refreshed:
            refreshed["refresh_token"] = self.token["refresh_token"]

        refreshed["expires_at"] = time.time() + refreshed.get("expires_in", 1800)
        self.token = refreshed
        self.save_token()
        print("🔄 Token refreshed.")
        return self.token

    def get_access_token(self):
        """Return a valid access token, refreshing if necessary"""
        if self.is_token_expired():
            print("Access token expired — refreshing...")
            self.refresh_token()
        return self.token["access_token"]

# ----------------------------
# Example usage (manual test)
# ----------------------------
if __name__ == "__main__":
    schwab = SchwabSession()

    if not schwab.token:
        schwab.authorize()

    print("Access Token:", schwab.get_access_token()[:40], "...")
