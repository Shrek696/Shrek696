"""GitHub language totals, in bytes, for public repositories owned by Shrek696."""
import json
import os
import re
import subprocess
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP

OWNER = "Shrek696"
PAGE_SIZE = 100


def public_get(path):
    """Fetch public GitHub data, passing GH_TOKEN via curl's stdin when available."""
    token = os.environ.get("GH_TOKEN", "")
    auth_args = []
    auth_header = b""
    if token:
        auth_args = ["--header", "@-"]
        auth_header = f"Authorization: Bearer {token}\n".encode()

    response = subprocess.run(
        [
            "curl", "--disable", "--fail", "--silent", "--show-error",
            "--connect-timeout", "10", "--max-time", "25", "--retry", "2",
            "--retry-max-time", "60", "--header", "Accept: application/vnd.github+json",
            "--header", "X-GitHub-Api-Version: 2022-11-28",
            *auth_args,
            "--user-agent", "Shrek696-public-languages",
            "--write-out", "\n%{http_code}", "https://api.github.com" + path,
        ],
        input=auth_header, check=True, stdout=subprocess.PIPE, timeout=100,
    )
    body, _, status = response.stdout.rpartition(b"\n")
    if status != b"200":
        raise ValueError(f"Unexpected response from the public GitHub API ({status!r})")
    return json.loads(body)


def collect(get=public_get):
    """Count each public non-fork once, including empty and archived repositories."""
    totals = Counter()
    seen = set()
    page = 1
    while True:
        repos = get(f"/users/{OWNER}/repos?type=owner&per_page={PAGE_SIZE}&page={page}")
        if not isinstance(repos, list):
            raise ValueError("Invalid repository listing")
        for repo in repos:
            if not isinstance(repo, dict):
                raise ValueError("Invalid repository metadata")
            if (repo.get("private") is True or repo.get("visibility") in ("private", "internal")
                    or repo.get("fork") is True):
                continue
            owner = repo.get("owner")
            if (not isinstance(owner, dict) or not isinstance(owner.get("login"), str)
                    or not owner["login"] or repo.get("private") is not False
                    or repo.get("visibility") != "public" or repo.get("fork") is not False):
                raise ValueError("Incomplete eligibility metadata. Keeping the last successful snapshot.")
            if owner["login"].casefold() != OWNER.casefold():
                continue
            identifier, name = repo.get("id"), repo.get("name")
            if type(identifier) is not int:
                raise ValueError("Missing repository ID")
            if (not isinstance(name, str) or name in (".", "..")
                    or not re.fullmatch(r"[a-zA-Z0-9._-]{1,100}", name)):
                raise ValueError("Invalid repository name")
            if identifier in seen:
                continue
            # Construct the URL here. Never follow URLs supplied in repository data.
            languages = get(f"/repos/{OWNER}/{name}/languages")
            if not isinstance(languages, dict):
                raise ValueError("Invalid language response")
            for language, count in languages.items():
                if (not isinstance(language, str) or not language.strip()
                        or not language.isprintable() or type(count) is not int or count < 0):
                    raise ValueError("Invalid language byte count or label")
                if count:
                    totals[language] += count
            seen.add(identifier)
        if len(repos) < PAGE_SIZE:
            return len(seen), dict(totals)
        page += 1


def percentage(count, total):
    """Round only for display. Arcs are always drawn from the actual byte counts."""
    if not total:
        return "0.00%"
    if 0 < count * 10000 < total:
        return "<0.01%"
    share = Decimal(count * 100) / total
    return f"{share.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}%"


def size_label(total):
    """Decimal SI units, so 1 MB is exactly one million bytes."""
    for unit, divisor in (("TB", 10**12), ("GB", 10**9), ("MB", 10**6), ("kB", 1000)):
        if total >= divisor:
            return f"{Decimal(total) / divisor:.2f} {unit}"
    return f"{total} B"
