import asyncio
import hashlib

import httpx
from apify import Actor

from parser import filter_items, parse_api_job, parse_notice_page

HEADERS = {"User-Agent": "BDGovJobCircularAPI/1.0 (+https://apify.com) public-notice-reader"}


async def fetch(client, url):
    r = await client.get(url, headers=HEADERS, follow_redirects=True, timeout=30)
    r.raise_for_status()
    return r.text


async def main():
    async with Actor:
        inp = await Actor.get_input() or {}
        keywords = inp.get("keywords") or []
        max_items = int(inp.get("maxItems") or 100)
        notice_urls = inp.get("noticeUrls") or []
        include_alljobs = inp.get("includeAlljobs", True)

        items = []
        async with httpx.AsyncClient() as client:
            if include_alljobs:
                # Alljobs homepage is a JS app; listings come from its public JSON API.
                search_terms = keywords or [""]
                seen_ids = set()
                for term in search_terms:
                    page = 1
                    while len(items) < max_items and page <= 30:
                        url = "https://alljobs.teletalk.com.bd/api/v1/published-jobs/search"
                        try:
                            r = await client.get(url, params={"searchKeyword": term, "page": page},
                                                 headers={**HEADERS, "Accept": "application/json"},
                                                 follow_redirects=True, timeout=30)
                            r.raise_for_status()
                            data = r.json()
                        except Exception as e:
                            Actor.log.warning(f"Alljobs API failed term={term!r} page={page}: {e}")
                            break
                        jobs = data.get("govtJobs") or []
                        if not jobs:
                            break
                        for job in jobs:
                            jid = job.get("job_primary_id") or job.get("job_id")
                            if jid in seen_ids:
                                continue
                            seen_ids.add(jid)
                            items.append(parse_api_job(job))
                        page += 1
                        await asyncio.sleep(0.5)  # be polite to the official API
            for url in notice_urls[:20]:
                try:
                    html = await fetch(client, url)
                    items.append(parse_notice_page(html, url))
                except Exception as e:
                    Actor.log.warning(f"Notice fetch failed {url}: {e}")
                await asyncio.sleep(1)  # be polite to official sites

        # API already applied keyword search; local filter would drop valid matches.
        items = items[:max_items] if include_alljobs else filter_items(items, keywords, max_items)
        for item in items:
            result = await Actor.charge(
                event_name="circular-result",
                idempotency_key=hashlib.sha256((item.get("organization", "") + str(item.get("applyUrl"))).encode()).hexdigest(),
            )
            if getattr(result, "event_charge_limit_reached", False) and getattr(result, "charged_count", 0) == 0:
                Actor.log.info("Charge limit reached, stopping.")
                break
            await Actor.push_data(item)
        Actor.log.info(f"Pushed {len(items)} circulars.")


if __name__ == "__main__":
    asyncio.run(main())
