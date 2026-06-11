#!/usr/bin/env python3
"""
Verify all Medicare Rate Announcement URLs for 2015-2026.
Tests multiple URL patterns to find working URLs.
"""
import urllib.request
import urllib.error
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

PATTERNS = [
    # Pattern A: announcements index subpage (2024+)
    "https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/{year}",
    # Pattern B: fact sheet (pre-2025 naming)
    "https://www.cms.gov/newsroom/fact-sheets/{year}-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    # Pattern C: fact sheet (2025+ naming)
    "https://www.cms.gov/newsroom/fact-sheets/{year}-medicare-advantage-part-d-rate-announcement",
    # Pattern D: old health-plans path (2015-2023)
    "https://www.cms.gov/medicare/health-plans/medicareadvtgspecratestats/announcements-and-documents/{year}",
]

def check_url(url, timeout=8):
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        return {'status': resp.status, 'url': resp.url}
    except urllib.error.HTTPError as e:
        return {'status': e.code, 'url': url}
    except Exception as e:
        return {'status': 'error', 'error': str(e)[:50], 'url': url}

def main():
    results = []
    for year in range(2015, 2027):
        print(f"Testing {year}...", end=" ", flush=True)
        best = None
        for pattern in PATTERNS:
            url = pattern.format(year=year)
            result = check_url(url)
            status = result.get('status')
            if isinstance(status, int) and status < 400:
                if best is None:
                    best = url
        if best:
            print(f"✓ {best}")
            results.append({'year': year, 'cms_url': best, 'live': True})
        else:
            print("✗ not found")
            results.append({'year': year, 'cms_url': None, 'live': False})
    
    print("\n=== RESULTS ===")
    for r in results:
        print(f"{r['year']}: {'LIVE' if r['live'] else '404'} → {r['cms_url'] or 'none'}")
    
    # Write CSV
    import csv
    with open('verified-urls.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['year', 'cms_url', 'live'])
        w.writeheader()
        w.writerows(results)
    print("\nSaved to verified-urls.csv")

if __name__ == '__main__':
    main()