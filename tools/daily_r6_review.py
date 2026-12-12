"""Collect public A7R VI research updates without connecting to a camera."""

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from zoneinfo import ZoneInfo


SONY = "https://support.sony.jp/electronics/support/e-mount-body-ilce-7-series/ilce-7rm6/downloads"
GH = "/opt/homebrew/bin/gh"
CAMSET_DEFINITIONS = "https://github.com/camset-dev/camset/tree/main/editor/definitions"
SOURCES = {
    "R6 service diagnostics": "repos/ma1co/Sony-PMCA-RE/issues/773",
    "R6 language request": "repos/ma1co/Sony-PMCA-RE/issues/722",
    "R6 CAMSET mapping": "repos/camset-dev/camset/issues/10",
    "PMCA-RE Reloaded": "repos/masterflai/pmca-re-reloaded/releases/latest",
    "Camset": "repos/camset-dev/camset/releases/latest",
    "fwtool support PR": "repos/ma1co/fwtool.py/pulls/52",
}


def run(*command):
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=30).stdout


def github(endpoint):
    return json.loads(run(GH, "api", endpoint))


def firmware_line():
    page = run("/usr/bin/curl", "-fsSL", "--max-time", "20", SONY)
    versions = sorted(set(re.findall(r"ILCE-7RM6 本体ソフトウェアアップデート Ver\.\s*([0-9.]+)", page)))
    if not versions:
        raise ValueError("Sony firmware listing did not match")
    return f"{', '.join(versions)} · [Sony Japan downloads]({SONY})"


def github_line(endpoint):
    item = github(endpoint)
    if "tag_name" in item:
        details = f"{item['tag_name']} · published {item['published_at']}"
    else:
        details = f"{item['state']} · updated {item['updated_at']}"
        if "comments" in item:
            details += f" · public replies {item['comments']}"
        if "head" in item:
            details += f" · head `{item['head']['sha']}`"
    return f"{details} · [source]({item['html_url']})"


def recent_issues(since):
    query = f'"ILCE-7RM6" in:title,body updated:>={since:%Y-%m-%d}'
    result = github("search/issues?" + urlencode({"q": query, "per_page": 30, "sort": "updated"}))
    if result["incomplete_results"]:
        raise ValueError("GitHub returned incomplete search results")
    terms = re.compile(r"languag|senser|firmware|diagnostic|camset|unlock|stills-only", re.I)
    return [
        f"- [{item['title']}]({item['html_url']}) · updated {item['updated_at']}"
        for item in result["items"] if terms.search(item["title"])
    ]


def camset_definition_line():
    files = github("repos/camset-dev/camset/contents/editor/definitions?ref=main")
    definitions = [
        file["name"]
        for file in files
        if file["name"].startswith("ILCE-7RM6_") and file["name"].endswith(".json")
    ]
    status = ", ".join(sorted(definitions)) if definitions else "Awaiting an R6 definition"
    return f"{status} · [Camset definitions]({CAMSET_DEFINITIONS})"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    now = datetime.now(ZoneInfo("Asia/Seoul"))
    lines = [f"# A7R VI research check — {now:%Y-%m-%d}", "", f"Checked at {now:%H:%M} KST.", ""]
    checks = {"Official firmware": firmware_line}
    for label, endpoint in SOURCES.items():
        checks[label] = lambda endpoint=endpoint: github_line(endpoint)
    checks["R6 CAMSET definition on main"] = camset_definition_line
    errors = (OSError, subprocess.SubprocessError, ValueError, KeyError)
    for label, check in checks.items():
        try:
            lines.append(f"- **{label}** · {check()}")
        except errors:
            lines.append(f"- **{label}** · Check failed. Current status is unknown.")
    lines.extend(["", "## Recent GitHub activity", ""])
    try:
        lines.extend(recent_issues(now - timedelta(days=3)) or ["No matching issues in the search result."])
    except errors:
        lines.append("GitHub search failed. Recent activity is unknown.")
    lines.extend(["", "Issue activity and tool releases require review before they count as evidence of a successful language change."])
    output.mkdir(parents=True, exist_ok=True)
    report = output / f"{now:%Y-%m-%d}.md"
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=output, delete_on_close=False) as temporary:
        temporary.write("\n".join(lines) + "\n")
        temporary.flush()
        Path(temporary.name).replace(report)
    print(report)


if __name__ == "__main__":
    main()
