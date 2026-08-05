#!/usr/bin/env python3
"""Refresh public creator and social trend signals.

Sources:
- Google Trends UK RSS
- YouTube official blog RSS
- Google News RSS searches limited to official TikTok and Meta domains

This uses rules, not AI. Human review is still required.
"""
from __future__ import annotations
import datetime as dt
import hashlib
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data.json"
UA = "Mozilla/5.0 (compatible; StrangeSignalsDashboard/1.0)"

FEEDS = [
    ("Google Trends UK", "Google", "Culture pulse", "https://trends.google.com/trending/rss?geo=GB"),
    ("YouTube Official Blog", "YouTube", "Platform update", "https://blog.youtube/feed/"),
    ("TikTok official news", "TikTok", "Platform update",
     "https://news.google.com/rss/search?q=" + urllib.parse.quote("site:newsroom.tiktok.com TikTok creator OR creators when:14d") + "&hl=en-GB&gl=GB&ceid=GB:en"),
    ("Meta / Instagram official news", "Instagram", "Platform update",
     "https://news.google.com/rss/search?q=" + urllib.parse.quote("site:about.fb.com/news Instagram creator OR Reels when:14d") + "&hl=en-GB&gl=GB&ceid=GB:en"),
]

CREATOR_WORDS = {
    "creator","creators","reels","shorts","tiktok","instagram","youtube","video","audio",
    "trend","trending","brand","brands","advertising","discovery","search","recommendation",
    "live","fandom","community","ai","content","social","influencer"
}

def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def text(node, name: str) -> str:
    el = node.find(name)
    return (el.text or "").strip() if el is not None else ""

def clean(value: str) -> str:
    value = re.sub(r"<[^>]+>", " ", value or "")
    value = re.sub(r"\s+", " ", value).strip()
    return value

def item_id(source: str, title: str) -> str:
    return hashlib.sha1(f"{source}|{title}".encode()).hexdigest()[:14]

def score_for(title: str, source: str) -> int:
    t = title.lower()
    score = 74
    if source == "Google Trends UK": score += 8
    if any(w in t for w in ("creator","reels","shorts","tiktok","instagram","youtube")): score += 7
    if any(w in t for w in ("launch","new","introducing","update","trend","viral")): score += 4
    return min(score, 95)

def stage_for(score: int, source: str) -> str:
    if source == "Google Trends UK" or score >= 88: return "Post now"
    if score >= 80: return "This week"
    return "Watch"

def generate_copy(title: str, platform: str, category: str) -> tuple[str,str,str]:
    lower = title.lower()
    if platform == "Google":
        why = "A fast search surge can create a short reactive-content window, but relevance should be checked before posting."
        idea = f"Story or Reel: Should creators join the conversation around “{title}”? Use a relevance, timing and value test."
        hook = "Fast attention is useful only when the connection feels credible."
    elif "ai" in lower:
        why = "AI-related platform changes can alter production expectations, disclosure requirements and audience trust."
        idea = f"Carousel: What “{title}” means for creators using AI in their workflow."
        hook = "The tool is not the strategy; the creator’s judgment is."
    elif any(w in lower for w in ("shorts","reels","video")):
        why = "Changes to short-form creation or distribution can affect format choice, retention and discoverability."
        idea = f"Reel: Three practical creator actions prompted by “{title}”."
        hook = "A platform update matters only when it changes what you should make next."
    else:
        why = "This may influence creator discovery, audience behaviour or the way brands structure social content."
        idea = f"Carousel: What creators and brands should learn from “{title}”."
        hook = "Translate the announcement into an action, not another news recap."
    return why, idea, hook

def parse_feed(source_name: str, platform: str, category: str, url: str) -> list[dict]:
    root = ET.fromstring(fetch(url))
    rows = []
    for item in root.findall(".//item")[:15]:
        title = clean(text(item, "title"))
        link = clean(text(item, "link"))
        desc = clean(text(item, "description"))
        published = clean(text(item, "pubDate"))
        if not title or not link: continue
        hay = f"{title} {desc}".lower()
        if source_name != "Google Trends UK" and not any(w in hay for w in CREATOR_WORDS):
            continue
        score = score_for(title, source_name)
        why, suggested, hook = generate_copy(title, platform, category)
        rows.append({
            "id": item_id(source_name, title),
            "platform": platform,
            "category": category,
            "stage": stage_for(score, source_name),
            "score": score,
            "title": title,
            "summary": desc[:360] if desc else f"A new signal identified through {source_name}.",
            "why_it_matters": why,
            "suggested_post": suggested,
            "hook": hook,
            "source_name": source_name,
            "source_url": link,
            "published_label": published or "Current"
        })
    return rows

def starter_signals() -> list[dict]:
    try:
        existing = json.loads(OUTPUT.read_text())
        return [x for x in existing.get("signals", []) if str(x.get("id","")).startswith("starter-")]
    except Exception:
        return []

def main() -> None:
    signals = starter_signals()
    errors = []
    for spec in FEEDS:
        try:
            signals.extend(parse_feed(*spec))
        except Exception as exc:
            errors.append(f"{spec[0]}: {exc}")
    unique = {}
    for x in signals:
        unique[x["id"]] = x
    signals = sorted(unique.values(), key=lambda x: x["score"], reverse=True)[:36]
    payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "signals": signals,
        "feed_errors": errors
    }
    OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {len(signals)} signals; {len(errors)} source errors")

if __name__ == "__main__":
    main()
