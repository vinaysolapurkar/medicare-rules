#!/usr/bin/env python3
"""Test old CMS URL patterns that may have been retired."""
import urllib.request, urllib.error, ssl, csv

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

PATTERNS_OLD = [
    # Pre-2023 fact sheet naming (before the URL redesign)
    "https://www.cms.gov/newsroom/fact-sheets/{year}-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    # CMS moved paths for health-plans
    "https://www.cms.gov/medicare/health-plans/medicareadvtgspecratestats/announcements-and-documents/{year}",
    "https://www.cms.gov/medicare/health-plans/medicareadvtgspecratestats/announcements-and-documents/{year}-announcement",
    # Maybe without the /medicare prefix
    "https://www.cms.gov/medicareadvtgspecratestats/announcements-and-documents/{year}",
    # Old fact sheet URL (even older naming)
    "https://www.cms.gov/newsroom/fact-sheets/{year}-announcement-medicare-advantage-capitation-rates",
    "https://www.cms.gov/newsroom/fact-sheets/cy{year}-medicare-advantage-capitation-rates",
]

def check(url, timeout=8):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return 0

results = []
for year in range(2015, 2023):
    found = None
    for p in PATTERNS_OLD:
        url = p.format(year=year)
        s = check(url)
        if 200 <= s < 400:
            found = url
            print(f"  ✓ {year} → {url} [{s}]")
            break
        else:
            print(f"  ✗ {year}/{p.split('{year}')[0].split('/')[-1]}... → {s}")
    results.append({'year': year, 'url': found, 'live': found is not None})

print("\nSUMMARY:")
for r in results:
    print(f"  {r['year']}: {'LIVE' if r['live'] else '404'} → {r['url'] or 'none'}")

with open('verified-old-urls.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['year','url','live'])
    w.writeheader(); w.writerows(results)