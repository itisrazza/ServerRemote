#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Fill the website's Get it section with the newest release's downloads.

Asks GitHub (through the `gh` CLI) for the newest published release,
pre-releases included, and replaces the `{{release-…}}` placeholders in the
staged page with its version, links and files, grouped by platform.

Usage: scripts/website-release.py <staged index.html> [owner/repo]
"""

import html
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

DEFAULT_REPO = "itisrazza/ServerRemote"
PLATFORMS = ("macos", "windows", "linux")
CHECKSUMS = "SHA256SUMS"


@dataclass(frozen=True)
class Asset:
    name: str
    url: str


@dataclass(frozen=True)
class Release:
    version: str
    url: str
    prerelease: bool
    assets: tuple[Asset, ...]


def gh_json(*args: str) -> object:
    result = subprocess.run(["gh", *args], capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gh {' '.join(args)} failed ({result.returncode}): {result.stderr.strip()}")
    return json.loads(result.stdout)


def fetch_release(repo: str) -> Release:
    releases = gh_json(
        "release", "list", "--repo", repo, "--exclude-drafts", "--limit", "1",
        "--json", "tagName",
    )
    if not releases:
        sys.exit(f"{repo} has no published releases")
    tag = releases[0]["tagName"]
    data = gh_json(
        "release", "view", tag, "--repo", repo,
        "--json", "tagName,url,isPrerelease,assets",
    )
    return Release(
        version=data["tagName"].removeprefix("v"),
        url=data["url"],
        prerelease=data["isPrerelease"],
        assets=tuple(Asset(asset["name"], asset["url"]) for asset in data["assets"]),
    )


def platform_of(release: Release, asset: Asset) -> str:
    platform = next(
        (p for p in PLATFORMS if asset.name.startswith(f"server-remote-{release.version}-{p}-")),
        None,
    )
    if platform is None:
        sys.exit(f"don't know which platform {asset.name} in {release.url} is for")
    return platform


def file_links(release: Release, platform: str) -> str:
    prefix = f"server-remote-{release.version}-{platform}-"
    links = [
        f'<a href="{html.escape(asset.url)}" title="{html.escape(asset.name)}">'
        f"<code>{html.escape(asset.name.removeprefix(prefix))}</code></a>"
        for asset in sorted(release.assets, key=lambda asset: "-arm64" in asset.name)
        if asset.name != CHECKSUMS and platform_of(release, asset) == platform
    ]
    if not links:
        sys.exit(f"{release.url} has no files for {platform}")
    return " ".join(links)


def checksums_url(release: Release) -> str:
    asset = next((a for a in release.assets if a.name == CHECKSUMS), None)
    if asset is None:
        sys.exit(f"{release.url} has no {CHECKSUMS}")
    return asset.url


def placeholders(release: Release) -> dict[str, str]:
    return {
        "release-version": html.escape(release.version),
        "release-note": " (a pre-release)" if release.prerelease else "",
        "release-url": html.escape(release.url),
        "release-sums-url": html.escape(checksums_url(release)),
        **{f"release-files-{p}": file_links(release, p) for p in PLATFORMS},
    }


def fill(page: str, values: dict[str, str]) -> str:
    missing = [key for key in values if f"{{{{{key}}}}}" not in page]
    if missing:
        sys.exit(f"page has no placeholder for {', '.join(missing)}")
    for key, value in values.items():
        page = page.replace(f"{{{{{key}}}}}", value)
    if "{{release-" in page:
        sys.exit("page has a {{release-…}} placeholder this script doesn't fill")
    return page


def main() -> None:
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    page_path = Path(sys.argv[1])
    repo = sys.argv[2] if len(sys.argv) == 3 else DEFAULT_REPO
    release = fetch_release(repo)
    page_path.write_text(fill(page_path.read_text(), placeholders(release)))


if __name__ == "__main__":
    main()
