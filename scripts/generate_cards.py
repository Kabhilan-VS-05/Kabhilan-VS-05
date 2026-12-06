"""Generate self-hosted SVG cards for the profile README.

Replaces the external github-readme-stats service (which is often down) with
static SVG files stored in this repository. Uses only the standard library.

Usage:  python scripts/generate_cards.py
Set GITHUB_TOKEN (optional) to avoid API rate limits.
"""
import json
import os
import textwrap
import urllib.request
from xml.sax.saxutils import escape

USER = "Kabhilan-VS-05"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
FEATURED = [
    ("a1-water-tech", "Live client platform: React web portal, Flutter app, Node.js and Flask backend."),
    ("API-Monitoring", "Real-time API health monitor for latency, failures and downtime, with alerts. 3rd Prize, Hackwave 3.0.1."),
    ("FindinFront", "Assistive Flutter app for visually impaired users: obstacle detection with speech and vibration alerts."),
    ("Prompt-Agent", "Prompt-driven AI agent that plans and runs tasks on local LLMs through Ollama."),
    ("GlobeTrotter", "Travel planner with trips, itineraries, budgets and tasks. Flutter, Riverpod and Firebase."),
    ("DirectFarm", "Platform connecting farmers directly with consumers for fair prices and less waste."),
]
BG, BORDER, TITLE, TEXT, MUTED, ACCENT = "#1a1b27", "#2f3349", "#70a5fd", "#c0caf5", "#8089b3", "#bf91f3"
LANG_COLORS = {
    "Python": "#3776AB", "Dart": "#00B4AB", "JavaScript": "#F1E05A", "HTML": "#E34C26",
    "CSS": "#563D7C", "Java": "#B07219", "C++": "#F34B7D", "C": "#555555",
    "TypeScript": "#3178C6", "PHP": "#4F5D95", "Jupyter Notebook": "#DA5B0B",
    "Kotlin": "#A97BFF", "Shell": "#89E051", "R": "#198CE7",
}
FONT = "font-family=\"Segoe UI, Ubuntu, 'Helvetica Neue', Arial, sans-serif\""


def api(path, graphql=None):
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {"User-Agent": "profile-cards", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if graphql:
        req = urllib.request.Request("https://api.github.com/graphql",
                                     data=json.dumps({"query": graphql}).encode(), headers=headers)
    else:
        req = urllib.request.Request("https://api.github.com/" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def card(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">'
            '<rect x="0.5" y="0.5" width="%d" height="%d" rx="8" fill="%s" stroke="%s"/>%s</svg>'
            % (w, h, w, h, w - 1, h - 1, BG, BORDER, body))


def repo_card(name, blurb, lang):
    lines = textwrap.wrap(blurb, 58)[:2]
    desc = "".join('<text x="20" y="%d" %s font-size="12" fill="%s">%s</text>' % (58 + i * 18, FONT, TEXT, escape(l))
                   for i, l in enumerate(lines))
    color = LANG_COLORS.get(lang, "#8089b3")
    body = (
        '<svg x="18" y="16" width="16" height="16" viewBox="0 0 16 16"><path fill="%s" d="M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 '
        '.75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 '
        '2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z"/></svg>'
        % TITLE
        + '<text x="42" y="30" %s font-size="15" font-weight="600" fill="%s">%s</text>' % (FONT, TITLE, escape(name))
        + desc
        + '<circle cx="26" cy="106" r="5" fill="%s"/><text x="38" y="110" %s font-size="12" fill="%s">%s</text>'
        % (color, FONT, MUTED, escape(lang or "Mixed"))
    )
    return card(420, 124, body)


def stats_card(stats):
    items = [("Public repositories", stats["repos"]), ("Contributions, last year", stats["contrib"]),
             ("Languages used", stats["langs"])]
    rows = "".join(
        '<text x="24" y="%d" %s font-size="13" fill="%s">%s</text><text x="300" y="%d" %s font-size="13" font-weight="600" fill="%s" text-anchor="end">%s</text>'
        % (66 + i * 26, FONT, TEXT, escape(k), 66 + i * 26, FONT, ACCENT, escape(str(v))) for i, (k, v) in enumerate(items))
    body = '<text x="24" y="32" %s font-size="16" font-weight="600" fill="%s">GitHub at a glance</text>%s' % (FONT, TITLE, rows)
    return card(324, 150, body)


def langs_card(langs):
    total = sum(langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: -kv[1])[:6]
    x, bar = 24.0, ""
    for name, v in top:
        w = 276.0 * v / total
        bar += '<rect x="%.1f" y="46" width="%.1f" height="9" fill="%s"/>' % (x, max(w, 2), LANG_COLORS.get(name, "#8089b3"))
        x += w
    clip = '<clipPath id="c"><rect x="24" y="46" width="276" height="9" rx="4.5"/></clipPath>'
    rows = "".join(
        '<circle cx="30" cy="%d" r="5" fill="%s"/><text x="42" y="%d" %s font-size="12" fill="%s">%s</text>'
        '<text x="300" y="%d" %s font-size="12" fill="%s" text-anchor="end">%.1f%%</text>'
        % (80 + i * 20, LANG_COLORS.get(n, "#8089b3"), 84 + i * 20, FONT, TEXT, escape(n), 84 + i * 20, FONT, MUTED, 100.0 * v / total)
        for i, (n, v) in enumerate(top))
    body = ('<text x="24" y="32" %s font-size="16" font-weight="600" fill="%s">Most used languages</text>%s<g clip-path="url(#c)">%s</g>%s'
            % (FONT, TITLE, clip, bar, rows))
    return card(324, 80 + len(top) * 20 + 14, body)


def main():
    os.makedirs(OUT, exist_ok=True)
    repos = [r for r in api("users/%s/repos?per_page=100" % USER) if not r["fork"]]
    info = {r["name"]: r for r in repos}
    langs = {}
    for r in repos:
        try:
            for k, v in api("repos/%s/%s/languages" % (USER, r["name"])).items():
                langs[k] = langs.get(k, 0) + v
        except Exception:
            pass
    user = api("users/" + USER)
    contrib = "-"
    try:
        q = '{ user(login:"%s") { contributionsCollection { contributionCalendar { totalContributions } } } }' % USER
        contrib = api(None, graphql=q)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception:
        pass
    for name, blurb in FEATURED:
        lang = (info.get(name) or {}).get("language")
        with open(os.path.join(OUT, "repo-%s.svg" % name.lower()), "w", encoding="utf-8") as f:
            f.write(repo_card(name, blurb, lang))
    with open(os.path.join(OUT, "stats.svg"), "w", encoding="utf-8") as f:
        f.write(stats_card({"repos": user["public_repos"], "contrib": contrib, "followers": user["followers"], "langs": len(langs)}))
    with open(os.path.join(OUT, "languages.svg"), "w", encoding="utf-8") as f:
        f.write(langs_card(langs))
    print("wrote cards to", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
