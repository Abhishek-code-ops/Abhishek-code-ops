import json
import os
import urllib.request
from collections import Counter

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "Abhishek-code-ops")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

LANG_COLORS = {
    "TypeScript": "#3178C6",
    "Python": "#3776AB",
    "Jupyter Notebook": "#F37626",
    "JavaScript": "#F7DF1E",
    "HTML": "#E34F26",
    "CSS": "#563D7C",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
}


def fetch_public_repos() -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{USERNAME}/repos?type=owner&per_page=100&page={page}"
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "telemetry-updater"})
        if TOKEN:
            req.add_header("Authorization", f"Bearer {TOKEN}")
        with urllib.request.urlopen(req, timeout=20) as resp:
            batch = json.loads(resp.read().decode("utf-8"))
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return [r for r in repos if not r.get("fork") and r.get("name") != USERNAME]


def build_svg(repos: list[dict]) -> str:
    total = len(repos)
    counts = Counter(r.get("language") or "Other" for r in repos)
    top = counts.most_common(4)
    other_count = sum(c for _, c in counts.most_common()[4:])
    if other_count:
        top.append(("Other", other_count))

    bar_width = 430
    x = 442
    bars = []
    legends = []
    legend_x = 448

    for idx, (lang, count) in enumerate(top):
        pct = round((count / total) * 100) if total else 0
        w = max(8, round((count / total) * bar_width)) if total else 0
        if idx == len(top) - 1:
            w = (442 + bar_width) - x
        color = LANG_COLORS.get(lang, "#64748B")
        rx = ' rx="6"' if idx == 0 or idx == len(top) - 1 else ""
        bars.append(f'  <rect x="{x}" y="52" width="{w}" height="12"{rx} fill="{color}" />')
        x += w

        label = "Jupyter" if lang == "Jupyter Notebook" else lang
        legends.append(
            f'  <circle cx="{legend_x}" cy="88" r="5" fill="{color}" />\n'
            f'  <text x="{legend_x + 12}" y="92" fill="#E2E8F0" font-family="Segoe UI, Inter, sans-serif" font-size="11">{label} ({pct}%)</text>'
        )
        legend_x += 108

    return f"""<svg width="100%" height="140" viewBox="0 0 900 140" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="topGrad" x1="0" y1="0" x2="900" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38BDF8" />
      <stop offset="100%" stop-color="#A855F7" />
    </linearGradient>
  </defs>

  <rect width="900" height="140" rx="10" fill="#0D1117" stroke="#1E293B" stroke-width="1" />
  <rect x="0" y="0" width="900" height="3" rx="1.5" fill="url(#topGrad)" />

  <text x="28" y="36" fill="#38BDF8" font-family="Segoe UI, Inter, sans-serif" font-size="14" font-weight="700" letter-spacing="0.5">
    PORTFOLIO SNAPSHOT
  </text>

  <text x="28" y="76" fill="#F8FAFC" font-family="Segoe UI, Inter, sans-serif" font-size="26" font-weight="700">{total}</text>
  <text x="28" y="98" fill="#94A3B8" font-family="Segoe UI, Inter, sans-serif" font-size="12">Public Projects</text>

  <text x="175" y="76" fill="#F8FAFC" font-family="Segoe UI, Inter, sans-serif" font-size="26" font-weight="700">AI / Full-Stack</text>
  <text x="175" y="98" fill="#94A3B8" font-family="Segoe UI, Inter, sans-serif" font-size="12">LLMs, RAG, FastAPI &amp; Next.js</text>

  <line x1="415" y1="24" x2="415" y2="116" stroke="#1E293B" stroke-width="1" />

  <text x="442" y="36" fill="#94A3B8" font-family="Segoe UI, Inter, sans-serif" font-size="12" font-weight="600" letter-spacing="0.5">
    PUBLIC REPOSITORY STACK
  </text>

  <rect x="442" y="52" width="{bar_width}" height="12" rx="6" fill="#1E293B" />
{chr(10).join(bars)}

{chr(10).join(legends)}

  <text x="442" y="116" fill="#64748B" font-family="Consolas, monospace" font-size="11">
    Primary Focus: Fact-Grounded LLMs • RAG • FastAPI • WebSockets • Genkit
  </text>
</svg>
"""


def main() -> None:
    repos = fetch_public_repos()
    svg = build_svg(repos)
    with open("telemetry.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
