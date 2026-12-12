"""Render the last fourteen GitHub contribution dates as an ASCII tide."""
import datetime as dt
import json
import math
from pathlib import Path
import subprocess

today = dt.datetime.now(dt.timezone.utc).date()
dates = [today - dt.timedelta(days=i) for i in reversed(range(14))]
query = """
query($start:DateTime!, $end:DateTime!) {
  user(login:"Sibozhu") {
    contributionsCollection(from:$start, to:$end) {
      commitContributionsByRepository(maxRepositories:100) {
        repository { isPrivate }
        contributions(first:30) { nodes { occurredAt commitCount } }
      }
    }
  }
}
"""
response = subprocess.check_output([
    "gh", "api", "graphql", "-f", f"query={query}",
    "-f", f"start={dates[0]}T00:00:00Z", "-f", f"end={today}T23:59:59Z"
])
repos = json.loads(response)["data"]["user"]["contributionsCollection"]
counts = dict.fromkeys(dates, 0)
for repo in repos["commitContributionsByRepository"]:
    if repo["repository"]["isPrivate"]:
        continue
    for day in repo["contributions"]["nodes"]:
        date = dt.date.fromisoformat(day["occurredAt"][:10])
        if date in counts:
            counts[date] += day["commitCount"]

v = list(counts.values())
scale = 81 / max(18, max(v))
svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 206" width="840" height="206" font-family="monospace" fill="#164758">
<title>Public commits from {dates[0]} to {today}</title>
<desc>{', '.join(map(str,v))}</desc>
<rect width="840" height="206" rx="12" fill="#eff7f7"/>
<text x="27" y="31" font-size="14" letter-spacing="1.6">PUBLIC COMMITS   /   14 DAYS</text>
<text x="811" y="32" text-anchor="end" font-size="18">{sum(v)} total</text>"""]
for i, n in enumerate(v):
    x = 43 + i * 58
    y = 147 - n * scale
    svg.append(f'<text x="{x}" y="{y-10:.1f}" text-anchor="middle" font-size="15">{n}</text>')
    if i in (0, 4, 9, 13):
        label = dates[i].strftime("%b %d")
        svg.append(f'<text x="{x}" y="191" font-size="13" text-anchor="middle">{label}</text>')

# Cosine interpolation keeps each crest aligned with its label.
for i in range(105):
    x = 4 + i * 8
    u = (x - 43) / 58
    j = max(0, min(12, math.floor(u)))
    t = max(0, min(1, u - j))
    value = v[j] + (v[j+1] - v[j]) * (1 - math.cos(math.pi*t)) / 2
    for k in range(14):
        y = 147 - scale*value + 8 + k*9 + math.sin(i*.32 + k*.35)*min(3,k)
        if y > 174:
            break
        char = '~' if k == 0 else '+:.-::..'[(i//3 + k*3) % 8]
        opacity = max(.23, 1 - k*.085)
        svg.append(f'<text x="{x}" y="{y:.1f}" font-size="12" fill="#00777a" opacity="{opacity:.2f}">{char}</text>')
Path('tide.svg').write_text('\n'.join(svg + ['</svg>', '']))
