"""Draw the ship-log graphics from LOG.md.

assets/calendar.svg: the last 6 weeks, one square a day, deeper orange for more ships.
assets/badge.svg: the date of the latest ship and the count for the last 30 days.

python3 scripts/build.py
"""
import os, re
from collections import Counter
from datetime import date, timedelta

HERE = os.path.join(os.path.dirname(__file__), "..")
CREAM, ORANGE, NAVY, BLUE = "#F8F3E9", "#E8783F", "#1D2A44", "#2456A6"
SHADES = ["#EDE5D6", "#F6C9A9", "#F0A170", ORANGE]
FONT = "Jost, Futura, 'Helvetica Neue', Arial, sans-serif"

ships = Counter(date.fromisoformat(d) for d in
                re.findall(r"^- (\d{4}-\d{2}-\d{2}):", open(os.path.join(HERE, "LOG.md")).read(), re.M))
today = max(ships) if ships else date.today()
weeks = 6
start = today - timedelta(days=today.weekday() + 7 * (weeks - 1))  # a Monday, five weeks before this one

cell, gap, left, top = 26, 5, 44, 48
w, h = left + weeks * (cell + gap) + 20, top + 7 * (cell + gap) + 34
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
       f'aria-label="Ship days, last 6 weeks"><rect width="{w}" height="{h}" rx="12" fill="{CREAM}"/>',
       f'<text x="{left}" y="28" font-family="{FONT}" font-size="12" font-weight="500" letter-spacing="2.4" fill="{BLUE}">SHIP DAYS</text>']
for i, label in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
    out.append(f'<text x="{left-8}" y="{top + i*(cell+gap) + 13}" text-anchor="end" font-family="{FONT}" font-size="10" fill="{NAVY}" opacity=".6">{label}</text>')
months = set()
for k in range(weeks * 7):
    d = start + timedelta(days=k)
    if d > today:
        break
    x, y = left + (k // 7) * (cell + gap), top + (k % 7) * (cell + gap)
    n = ships.get(d, 0)
    fill = SHADES[min(n, 3)] if n else SHADES[0]
    out.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="{fill}"><title>{d:%-d %b}: {n}</title></rect>')
    if d.day <= 7 and d.weekday() == 0 and (d.year, d.month) not in months:
        months.add((d.year, d.month))
        out.append(f'<text x="{x}" y="{h-12}" font-family="{FONT}" font-size="10" fill="{NAVY}" opacity=".6">{d:%b}</text>')
out.append("</svg>")
open(os.path.join(HERE, "assets", "calendar.svg"), "w").write("\n".join(out))

recent = sum(n for d, n in ships.items() if d > today - timedelta(days=30))
label, value = "SHIPPED", f"{today.day} {today:%b %Y} · {recent} in 30 days"
lw, vw = 84, 18 + len(value) * 7
badge = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lw+vw}" height="24" viewBox="0 0 {lw+vw} 24" role="img" aria-label="{label}: {value}">'
         f'<rect width="{lw+vw}" height="24" rx="6" fill="{CREAM}"/><rect width="{lw}" height="24" rx="6" fill="{BLUE}"/><rect x="{lw-6}" width="6" height="24" fill="{BLUE}"/>'
         f'<text x="{lw/2}" y="16" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="500" letter-spacing="2" fill="{CREAM}">{label}</text>'
         f'<text x="{lw+10}" y="16" font-family="{FONT}" font-size="11" font-weight="500" fill="{NAVY}">{value}</text></svg>')
open(os.path.join(HERE, "assets", "badge.svg"), "w").write(badge)
print(f"{sum(ships.values())} ships, latest {today}, {recent} in 30 days")
