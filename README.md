# Medicare Rules Repository (2015–2026)

**Status: Partially complete** — major source gaps identified.

## What's Here

```
medicare-rules/
├── README.md                        ← You are here
├── annual-rate-announcements/
│   ├── README.md
│   ├── data.csv                     ← All years + verification status
│   ├── verify-urls.py               ← URL verification script (run this)
│   ├── verify-old-urls.py           ← Old URL pattern tester
│   ├── fetch-all.py                 ← Full fetcher (live + Wayback)
│   ├── fetch-report.json            ← Results from last run
│   ├── verified-urls.csv            ← Verified live URLs (2023-2026)
│   └── archive/
│       ├── 2023-announcement.html    ← 66 KB ✓ (LIVE)
│       ├── 2024-announcement.html    ← 197 KB ✓ (LIVE)
│       ├── 2025-announcement.html    ← 197 KB ✓ (LIVE)
│       └── 2026-announcement.html    ← 197 KB ✓ (LIVE)
├── federal-register-final-rules/
│   ├── README.md
│   └── FR-URLs-by-year.csv          ← 2015-2025, not yet verified
└── cfr-title-42/
    ├── README.md
    └── fetch-cfr.sh
```

## Data Verification Status

| Category | Years | Source | Status |
|----------|-------|--------|--------|
| Annual Rate Announcements | 2023-2026 | Live CMS | ✓ Downloaded (4/4) |
| Annual Rate Announcements | 2015-2022 | Wayback | ✗ Not archived |
| Federal Register Final Rules | 2015-2025 | federalregister.gov | URLs in CSV, not verified |
| CFR Title 42 | Current | ecfr.gov | Scripts ready, not run |

## Annual Rate Announcements — Key Finding

**2015-2022 URLs are dead and not archived.** CMS restructured CMS.gov around 2022-2023. The old fact sheet URLs (like `cms.gov/newsroom/fact-sheets/2015-medicare-advantage-capitation-rates-and-part-d-payment-parameters`) were never archived by Wayback — they returned 404 before Wayback could crawl them.

**2023 onward are live** at the new announcements index path.

### Verified URLs (2023-2026):
- **2023**: https://www.cms.gov/newsroom/fact-sheets/2023-medicare-advantage-part-d-rate-announcement
- **2024**: https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/2024
- **2025**: https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/2025
- **2026**: https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/2026

### To get 2015-2022:
1. **CMS HPMS** — the Health Plan Management System has historical announcements, requires CMS user account
2. **Federal Register** — each year's Advance Notice and Final Rule has the same data, indexed at federalregister.gov
3. **Third-party archives** — Wolters Kluwer, CCH, Medicare Today all have historical copies (paid)

## Running the Fetcher

```bash
cd /Users/popeye/medicare-rules/annual-rate-announcements
python3 verify-urls.py           # Test all URL patterns
python3 fetch-all.py             # Download all available years
```

## Federal Register Rules

The FR-URLs-by-year.csv has the Federal Register document IDs and URLs for each year's Part C & D final rule. These are the official rulemaking documents that contain the actual regulatory text. FR URLs work in browser (federalregister.gov is accessible).

## Disclaimer

Rules may have been amended after the dates shown. Verify against current CMS guidance for compliance purposes.