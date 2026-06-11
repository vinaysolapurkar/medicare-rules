# Annual Rate Announcements (2015–2026)

The Medicare Advantage (Part C) and Part D payment rate announcements. These are the primary annual documents that set payment parameters for MA plans.

## Files

- `data.csv` — All years with URL verification status
- `fetch-all.py` — Main fetcher (live CMS 2023+, Wayback 2015-2022)
- `verify-urls.py` — URL pattern tester
- `archive/` — Downloaded announcement HTML pages
- `fetch-report.json` — Last run results

## Verification Status

| Year | Status | URL |
|------|--------|-----|
| 2015 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2016 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2017 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2018 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2019 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2020 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2021 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2022 | ✗ Not archived | Old URL retired before Wayback crawl |
| 2023 | ✓ Live (67 KB) | fact-sheet URL |
| 2024 | ✓ Live (197 KB) | announcements index URL |
| 2025 | ✓ Live (197 KB) | announcements index URL |
| 2026 | ✓ Live (197 KB) | announcements index URL |

## URL Pattern Change

CMS restructured CMS.gov around 2022-2023:
- **Old (2015-2022)**: `cms.gov/newsroom/fact-sheets/YYYY-medicare-advantage-capitation-rates-and-part-d-payment-parameters`
- **New (2023)**: `cms.gov/newsroom/fact-sheets/YYYY-medicare-advantage-part-d-rate-announcement`
- **Newest (2024+)**: `cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/YYYY`

The old URLs were never archived — CMS killed them before Wayback could crawl them.

## Getting 2015-2022

Options:
1. **Federal Register** — the annual Advance Notice (Oct/Nov) and Final Rule (Apr/May) for each year contain identical payment parameters. See `../federal-register-final-rules/FR-URLs-by-year.csv`
2. **CMS HPMS** — requires CMS user account, has full archive
3. **Commercial** — Wolters Kluwer, CCH, Medicare Today archive (paid)
4. **Direct request** — CMS media relations: newsroom@cms.hhs.gov