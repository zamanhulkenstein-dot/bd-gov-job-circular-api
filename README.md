# Bangladesh Government Job Circular API

Get **open Bangladesh government job circulars** as clean structured data — no manual checking of portals every day.

## What it does
- Reads current listings from **Teletalk Alljobs** (alljobs.teletalk.com.bd): organization name, number of openings, apply/detail link.
- Optionally extracts official notice pages you provide (BPSC, Bangladesh Bank, ministry `.gov.bd` pages): title, dates found, circular PDF links, apply link.
- Keyword filter (e.g. `bank`, `police`, `teacher`) and result limit.
- Output as JSON, CSV or Excel, or pull via the Apify API. Schedule it daily and connect to Telegram, WhatsApp, Google Sheets, Make, Zapier or n8n for automatic job alerts.

## Who is it for
Job portals and circular websites, coaching centers, Facebook/Telegram job-alert pages, HR researchers, and AI agents that answer "which government jobs are open in Bangladesh right now?"

## Input
| Field | Description |
|---|---|
| `keywords` | Only return circulars matching these words (empty = all) |
| `maxItems` | Maximum results to return (default 100) |
| `includeAlljobs` | Include Teletalk Alljobs listings (default true) |
| `noticeUrls` | Extra official notice URLs to extract (max 20) |

## Output example
```json
{
  "organization": "Anti-Corruption Commission(ACC)",
  "openings": 8,
  "applyUrl": "https://alljobs.teletalk.com.bd/...",
  "source": "Teletalk Alljobs",
  "sourceUrl": "https://alljobs.teletalk.com.bd/",
  "status": "listed"
}
```

## Pricing
Pay per event: **$5 per 1,000 circulars returned** (`circular-result` event, $0.005 per result). A typical run returning 50–150 circulars costs about $0.25–$0.75 in event charges; whether platform usage is included or charged separately depends on the monetization settings chosen in Apify Console at publication. Set a maximum charge per run in the Console to control spend.

## Notes
Public recruitment notices only. No login, no personal data, no application submission. Always confirm deadlines and eligibility on the official circular before applying. This Actor is not affiliated with Teletalk, BPSC or the Government of Bangladesh.
