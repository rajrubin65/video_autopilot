import asyncio
import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Set
from urllib.parse import quote_plus
import httpx

logger = logging.getLogger("creator_studio.pipeline_data_fetcher")


class PipelineDataFetcher:
    """Fetches live topic items for automated video pipelines."""

    async def fetch_items(
        self,
        criteria: Dict[str, Any],
        exclude_titles: Optional[Set[str]] = None,
    ) -> List[Dict[str, Any]]:
        query = (criteria.get("query") or "AI daily news and open source tools").strip()
        sources = criteria.get("sources") or ["ai_news", "github_opensource"]
        max_items = int(criteria.get("max_items") or 6)
        recency_hours = int(criteria.get("recency_hours") or 48)
        exclude_lower = {t.lower().strip() for t in (exclude_titles or set()) if t}

        collected: List[Dict[str, Any]] = []
        per_source = max(2, (max_items + len(sources) - 1) // max(1, len(sources)))

        async def _safe_ai_news() -> List[Dict[str, Any]]:
            hn_items, gn_items = await asyncio.gather(
                self._fetch_hn_news(query, per_source, recency_hours),
                self._fetch_google_news_rss(query, per_source),
            )
            return (hn_items[:max(1, per_source // 2)] + gn_items[:max(1, per_source - per_source // 2)])[:per_source]

        async def _safe_github() -> List[Dict[str, Any]]:
            return (await self._fetch_github_repos(query, per_source, recency_hours))[:per_source]

        async def _safe_youtube() -> List[Dict[str, Any]]:
            try:
                return (await asyncio.wait_for(self._fetch_youtube_search(query, per_source), timeout=12.0))[:per_source]
            except asyncio.TimeoutError:
                logger.warning("YouTube search timed out after 12s; skipping YouTube items for this run.")
                return []

        tasks = []
        if "ai_news" in sources:
            tasks.append(_safe_ai_news())
        if "github_opensource" in sources:
            tasks.append(_safe_github())
        if "youtube_trends" in sources:
            tasks.append(_safe_youtube())

        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            for res in results:
                if isinstance(res, list):
                    collected.extend(res)

        # Deduplicate by title and skip previously covered items
        seen: Set[str] = set()
        unique_items: List[Dict[str, Any]] = []
        for item in collected:
            title_key = (item.get("title") or "").strip().lower()
            if not title_key or title_key in seen or title_key in exclude_lower:
                continue
            seen.add(title_key)
            unique_items.append(item)
            if len(unique_items) >= max_items:
                break

        if not unique_items:
            unique_items.append({
                "source": "Pipeline Topic",
                "title": query,
                "url": "",
                "summary": f"Daily briefing on {query}",
                "published_at": datetime.now(timezone.utc).isoformat(),
            })

        return unique_items

    async def _fetch_hn_news(self, query: str, limit: int, recency_hours: int) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        since_ts = int((datetime.now(timezone.utc) - timedelta(hours=max(24, recency_hours))).timestamp())
        # Use concise keywords for HN Algolia search so long phrases still match
        stop = {"latest", "daily", "news", "best", "top", "and", "the", "for", "with", "tools", "open", "source", "related"}
        kw_tokens = list(dict.fromkeys(w for w in query.split() if w.lower() not in stop))
        search_q = " ".join(kw_tokens[:3]) or "AI"
        url = (
            f"https://hn.algolia.com/api/v1/search_by_date"
            f"?query={quote_plus(search_q)}&tags=story&numericFilters=created_at_i>{since_ts}&hitsPerPage={limit}"
        )
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    for hit in resp.json().get("hits", []):
                        title = hit.get("title") or hit.get("story_title")
                        if not title:
                            continue
                        items.append({
                            "source": "Hacker News",
                            "title": title,
                            "url": hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}",
                            "summary": f"{hit.get('points', 0)} points, {hit.get('num_comments', 0)} comments",
                            "published_at": hit.get("created_at") or datetime.now(timezone.utc).isoformat(),
                        })
        except Exception as e:
            logger.warning(f"HN news fetch failed: {e}")
        return items

    async def _fetch_google_news_rss(self, query: str, limit: int) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        rss_url = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en"
        try:
            async with httpx.AsyncClient(timeout=12.0, follow_redirects=True) as client:
                resp = await client.get(rss_url)
                if resp.status_code == 200:
                    root = ET.fromstring(resp.text)
                    for item_el in root.findall(".//item")[:limit]:
                        title = (item_el.findtext("title") or "").strip()
                        link = (item_el.findtext("link") or "").strip()
                        pub_date = (item_el.findtext("pubDate") or "").strip()
                        if title:
                            items.append({
                                "source": "Google News",
                                "title": title,
                                "url": link,
                                "summary": "Top trending news story",
                                "published_at": pub_date or datetime.now(timezone.utc).isoformat(),
                            })
        except Exception as e:
            logger.warning(f"Google News RSS fetch failed: {e}")
        return items

    async def _fetch_github_repos(self, query: str, limit: int, recency_hours: int) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        since_date = (datetime.now(timezone.utc) - timedelta(days=max(14, recency_hours // 24))).strftime("%Y-%m-%d")
        stop = {"latest", "daily", "news", "best", "top", "and", "the", "for", "with", "tools", "open", "source", "related"}
        kw_tokens = list(dict.fromkeys(w for w in query.split() if w.lower() not in stop))[:2]
        topic_expr = " ".join(kw_tokens) if kw_tokens else "AI"
        gh_query = f"({topic_expr} OR LLM OR agent) created:>{since_date}"
        url = f"https://api.github.com/search/repositories?q={quote_plus(gh_query)}&sort=stars&order=desc&per_page={limit}"
        try:
            async with httpx.AsyncClient(
                timeout=12.0,
                headers={"Accept": "application/vnd.github+json", "User-Agent": "VideoAgent-Studio"},
            ) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    for repo in resp.json().get("items", []):
                        items.append({
                            "source": "GitHub Open-Source",
                            "title": f"{repo.get('full_name')} ({repo.get('stargazers_count', 0)} stars)",
                            "url": repo.get("html_url") or "",
                            "summary": (repo.get("description") or "Trending open-source repository")[:200],
                            "published_at": repo.get("pushed_at") or datetime.now(timezone.utc).isoformat(),
                        })
        except Exception as e:
            logger.warning(f"GitHub repo fetch failed: {e}")
        return items

    async def _fetch_youtube_search(self, query: str, limit: int) -> List[Dict[str, Any]]:
        items: List[Dict[str, Any]] = []
        try:
            from app.core.database import SessionLocal
            from app.models.entities import Trend

            db = SessionLocal()
            try:
                stop = {"latest", "daily", "news", "best", "top", "and", "the", "for", "with", "tools", "open", "source", "related"}
                kw_tokens = [w.lower() for w in query.split() if w.lower() not in stop][:3]
                trends = db.query(Trend).filter(Trend.is_mock == False).order_by(Trend.trend_score.desc()).limit(30).all()
                matched = [
                    t for t in trends
                    if not kw_tokens or any(k in (t.title or "").lower() for k in kw_tokens)
                ]
                for t in matched[:limit]:
                    items.append({
                        "source": "YouTube",
                        "title": t.title,
                        "url": t.url,
                        "summary": f"Channel: {t.channel_title} • {t.view_count:,} views",
                        "published_at": t.published_at.isoformat() if t.published_at else datetime.now(timezone.utc).isoformat(),
                    })
            finally:
                db.close()
        except Exception as e:
            logger.warning(f"YouTube trend lookup failed: {e}")
        return items

    def build_topic_brief(self, query: str, items: List[Dict[str, Any]]) -> str:
        lines = [f"Daily Briefing Topic: {query}", "Key Verified Findings:"]
        for idx, item in enumerate(items, 1):
            lines.append(f"{idx}. [{item.get('source')}] {item.get('title')} — {item.get('summary', '')}")
        return "\n".join(lines)


pipeline_data_fetcher = PipelineDataFetcher()
