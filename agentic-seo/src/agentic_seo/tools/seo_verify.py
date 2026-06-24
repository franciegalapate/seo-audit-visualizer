"""Run bundled SEO verification scripts against the live site."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

from agentic_seo.config import Settings


class SEOVerifier:
    def __init__(self, settings: Settings) -> None:
        self.scripts_dir = Path(str(settings.seo_scripts_dir)).expanduser()
        self.site_url = settings.site_url.rstrip("/") + "/"

    def _run(self, script: str, *args: str) -> dict:
        script_path = self.scripts_dir / script
        if not script_path.exists():
            return {"ok": False, "error": f"Script not found: {script_path}"}
        try:
            proc = subprocess.run(
                ["python3", str(script_path), self.site_url, *args],
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            return {
                "ok": proc.returncode == 0,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "returncode": proc.returncode,
            }
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "timeout"}

    def broken_links(self) -> dict:
        return self._run("broken_links.py", "--workers", "3")

    def social_meta(self) -> dict:
        return self._run("social_meta.py")

    def parse_homepage(self) -> dict:
        fetch = self._run("fetch_page.py", "--output", "/tmp/agentic-seo-page.html")
        if not fetch.get("ok"):
            return fetch
        parse_script = self.scripts_dir / "parse_html.py"
        if not parse_script.exists():
            return {"ok": False, "error": "parse_html.py not found"}
        proc = subprocess.run(
            [
                "python3",
                str(parse_script),
                "/tmp/agentic-seo-page.html",
                "--url",
                self.site_url,
                "--json",
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        if proc.returncode != 0:
            return {"ok": False, "stderr": proc.stderr}
        try:
            return {"ok": True, "data": json.loads(proc.stdout)}
        except json.JSONDecodeError:
            return {"ok": False, "stdout": proc.stdout}

    def phase1_checks(self) -> dict:
        parse = self.parse_homepage()
        broken = self.broken_links()
        checks = {
            "title_present": bool(parse.get("data", {}).get("title")),
            "meta_description_present": bool(parse.get("data", {}).get("meta_description")),
            "php_leak_absent": True,
            "staging_port_absent": True,
            "broken_internal_count": 0,
        }
        html_fetch = subprocess.run(
            ["curl", "-sL", self.site_url],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        html = html_fetch.stdout
        checks["php_leak_absent"] = "<?php echo" not in html
        checks["staging_port_absent"] = ":45050" not in html

        if broken.get("stdout"):
            import re

            match = re.search(r"Broken:\s*(\d+)", broken["stdout"])
            if match:
                checks["broken_internal_count"] = int(match.group(1))

        checks["passed"] = (
            checks["title_present"]
            and checks["meta_description_present"]
            and checks["php_leak_absent"]
            and checks["staging_port_absent"]
            and checks["broken_internal_count"] == 0
        )
        return {"checks": checks, "parse": parse, "broken_links": broken}
