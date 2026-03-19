"""
Shared Tines API client. Loaded by all read and write scripts.
Requires .env with: TINES_TENANT_DOMAIN, TINES_API_KEY, TINES_TEAM_NAME
"""

import os
from dotenv import load_dotenv
import requests

load_dotenv()

REQUIRED_VARS = ["TINES_TENANT_DOMAIN", "TINES_API_KEY", "TINES_TEAM_NAME"]


class TinesClient:
    def __init__(self):
        missing = [v for v in REQUIRED_VARS if not os.getenv(v)]
        if missing:
            raise EnvironmentError(
                f"Missing required environment variables: {', '.join(missing)}\n"
                f"Check your .env file."
            )

        self.tenant_domain = os.getenv("TINES_TENANT_DOMAIN").rstrip("/")
        self.api_key = os.getenv("TINES_API_KEY")
        self.team_name = os.getenv("TINES_TEAM_NAME")
        self.base_url = f"https://{self.tenant_domain}/api/v1"
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        })
        self._team_id_cache = None

    # -------------------------------------------------------------------------
    # Core HTTP methods
    # -------------------------------------------------------------------------

    def get(self, path, params=None):
        url = f"{self.base_url}{path}"
        resp = self.session.get(url, params=params)
        resp.raise_for_status()
        return resp.json()

    def get_all(self, path, key, params=None):
        """Paginate through all pages and return a flat list under `key`."""
        params = dict(params or {})
        params["per_page"] = 500
        results = []
        page = 1
        while True:
            params["page"] = page
            data = self.get(path, params=params)
            items = data.get(key, [])
            results.extend(items)
            meta = data.get("meta", {})
            if not meta.get("next_page_link") or len(items) == 0:
                break
            page += 1
        return results

    def post(self, path, payload):
        url = f"{self.base_url}{path}"
        resp = self.session.post(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def put(self, path, payload):
        url = f"{self.base_url}{path}"
        resp = self.session.put(url, json=payload)
        resp.raise_for_status()
        return resp.json()

    def delete(self, path):
        url = f"{self.base_url}{path}"
        resp = self.session.delete(url)
        resp.raise_for_status()
        return resp.status_code

    # -------------------------------------------------------------------------
    # Team resolution
    # -------------------------------------------------------------------------

    def resolve_team_id(self):
        """Resolve TINES_TEAM_NAME to a team ID. Cached after first call."""
        if self._team_id_cache:
            return self._team_id_cache
        teams = self.get_all("/teams", "teams")
        for team in teams:
            if team.get("name", "").lower() == self.team_name.lower():
                self._team_id_cache = team["id"]
                return self._team_id_cache
        raise ValueError(
            f"Team '{self.team_name}' not found in tenant. "
            f"Available teams: {[t['name'] for t in teams]}"
        )
