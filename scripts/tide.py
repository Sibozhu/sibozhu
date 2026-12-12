"""Render the last fourteen GitHub contribution dates in both ocean banners."""
import datetime as dt
import json
import random
import re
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
dates = f"Public commits from {dates[0]} to {today}"
rng = random.Random(dates)


def build(static):
    path = Path("assets/still.svg" if static else "assets/shoal.svg")
    original = path.read_text()
    # Keep the embedded media unchanged so Git can delta-compress updates.
    pic = re.search(r'<image [^>]*href="(data:image/[^"]+)"', original)[1]
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 414" width="1000" height="414"><title>Sibo Zhu · 朱思博 — Finding signal in the noise. {dates} — {sum(v)}</title><defs><clipPath id="edge"><rect width="1000" height="414" rx="14"/></clipPath></defs><g clip-path="url(#edge)"><image width="1000" height="414" href="{pic}"/>'''
    if not static:
        for route,d,phase in [('M-125 110 C140 -12 223 123 413 75 S760 5 1130 133',19.13,6.7),('M1160 345 C740 412 759 277 463 345 S164 290 -140 371',27.37,11.3),('M92 -80 C110 115 243 123 107 270 S132 400 202 503',17.71,6.4),('M880 515 C970 302 764 303 887 155 S823 11 781 -102',21.49,2)]:
            for k in range(10):
                off=rng.uniform(-19,19);delay=phase+rng.uniform(-1.5,1.5);scale=rng.uniform(.7,1.2);alpha=rng.uniform(.46,.87);period=rng.uniform(1.9,3.4)
                s+=f'<g><animateMotion dur="{d}s" begin="-{delay:.2f}s" repeatCount="indefinite" rotate="auto" path="{route}"/><g transform="translate(0 {off:.2f}) scale({scale:.2f})"><path fill="#9eeedc" opacity="{alpha:.2f}" d="M-2 0Q0 -2.2 4 0 Q0 2.2 -2 0 L-4 -1.3V1.3Z"><animateTransform attributeName="transform" type="translate" values="0 0;0 3;0 0;0 -3;0 0" dur="{period:.2f}s" repeatCount="indefinite"/></path></g></g>'
    s+=f'<rect x="280" y="239" width="440" height="41" rx="20.5" fill="#071311" fill-opacity=".9"/><text x="583" text-anchor="end" y="265" font-family="monospace" fill="#b7d6ce" font-size="16" letter-spacing=".2">{sum(v)} PUBLIC COMMITS · 14 DAYS</text>'
    for i,n in enumerate(v):
        h=2+n*20/max(1,max(v))
        s+=f'<rect x="{604+i*7}" y="{270-h:.1f}" width="4.6" height="{h:.1f}" rx="1.3" fill="#89e4c8" opacity="{.38 if not n else .96}"/>'
    path.write_text(s+'</g></svg>')


build(False)
build(True)
