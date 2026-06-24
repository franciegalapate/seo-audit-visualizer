"""WordPress REST API client for applying SEO fixes."""

from __future__ import annotations

import base64
import json
from typing import Any

import httpx

from agentic_seo.config import Settings


class WordPressClient:
    def __init__(self, settings: Settings) -> None:
        self.base = settings.wp_base_url.rstrip("/")
        self.auth = (settings.wp_username, settings.wp_app_password)
        self.timeout = 30.0

    def _headers(self) -> dict[str, str]:
        return {"Content-Type": "application/json"}

    def get(self, path: str, params: dict | None = None) -> Any:
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.get(
                f"{self.base}/wp-json{path}",
                auth=self.auth,
                params=params or {},
            )
            resp.raise_for_status()
            return resp.json()

    def post(self, path: str, payload: dict) -> Any:
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(
                f"{self.base}/wp-json{path}",
                auth=self.auth,
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()

    def patch(self, path: str, payload: dict) -> Any:
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.patch(
                f"{self.base}/wp-json{path}",
                auth=self.auth,
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()

    def find_page_by_slug(self, slug: str) -> dict | None:
        pages = self.get("/wp/v2/pages", {"slug": slug, "per_page": 5})
        for page in pages:
            if page.get("slug") == slug:
                return page
        return pages[0] if pages else None

    def get_homepage(self) -> dict | None:
        for slug in ("home", ""):
            page = self.find_page_by_slug(slug) if slug else None
            if page:
                return page
        settings = self.get("/wp/v2/settings")
        front_id = settings.get("page_on_front")
        if front_id:
            return self.get(f"/wp/v2/pages/{front_id}")
        pages = self.get("/wp/v2/pages", {"per_page": 1, "orderby": "menu_order"})
        return pages[0] if pages else None

    def update_page_content(self, page_id: int, content: str) -> dict:
        return self.patch(f"/wp/v2/pages/{page_id}", {"content": content})

    def replace_in_page_content(self, page_id: int, current_content: str, replacements: dict[str, str]) -> dict:
        updated = current_content
        applied: list[str] = []
        for old, new in replacements.items():
            if old in updated:
                updated = updated.replace(old, new)
                applied.append(f"{old[:40]}... -> {new[:40]}...")
        if not applied:
            return {"page_id": page_id, "applied": [], "skipped": True}
        result = self.update_page_content(page_id, updated)
        return {"page_id": page_id, "applied": applied, "revision": result.get("modified")}

    def set_aioseo_meta(self, page_id: int, title: str | None = None, description: str | None = None) -> dict:
        """Update AIOSEO fields via post meta if the REST meta endpoint is exposed."""
        meta: dict[str, str] = {}
        if title:
            meta["_aioseo_title"] = title
            meta["_aioseo_og_title"] = title
            meta["_aioseo_twitter_title"] = title
        if description:
            meta["_aioseo_description"] = description
            meta["_aioseo_og_description"] = description
            meta["_aioseo_twitter_description"] = description
        if not meta:
            return {"page_id": page_id, "meta": {}}
        return self.patch(f"/wp/v2/pages/{page_id}", {"meta": meta})

    def noindex_page_by_slug(self, slug: str) -> dict:
        page = self.find_page_by_slug(slug)
        if not page:
            return {"slug": slug, "error": "page_not_found"}
        page_id = page["id"]
        return self.patch(
            f"/wp/v2/pages/{page_id}",
            {"meta": {"_aioseo_robots_noindex": "true"}},
        )

    def fetch_raw_html(self, url: str) -> str:
        with httpx.Client(timeout=self.timeout, follow_redirects=True) as client:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.text


def build_organization_schema(site_url: str, settings_data: dict | None = None) -> dict:
    settings_data = settings_data or {}
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": f"{site_url.rstrip('/')}/#organization",
                "name": settings_data.get("name", "Makerspace Innovhub"),
                "url": site_url.rstrip("/"),
                "logo": settings_data.get(
                    "logo",
                    f"{site_url.rstrip('/')}/wp-content/uploads/2025/05/logo-transparent-BwAqzOCM-1024x330.png",
                ),
                "sameAs": [
                    "https://www.facebook.com/makerspaceinnovhub",
                    "https://www.linkedin.com/company/makerspace-innovhub-opc",
                    "https://x.com/makerspaceinnov",
                ],
            },
            {
                "@type": "ProfessionalService",
                "@id": f"{site_url.rstrip('/')}/#service",
                "name": "Makerspace Innovhub",
                "url": site_url.rstrip("/"),
                "telephone": "+63-917-179-8813",
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": "001 Zinnia St., Nilombot",
                    "addressLocality": "Mapandan",
                    "addressRegion": "Pangasinan",
                    "addressCountry": "PH",
                },
                "areaServed": "Philippines",
                "parentOrganization": {"@id": f"{site_url.rstrip('/')}/#organization"},
            },
        ],
    }


def schema_to_html_snippet(schema: dict) -> str:
    payload = json.dumps(schema, indent=2)
    return f'<script type="application/ld+json">\n{payload}\n</script>'
