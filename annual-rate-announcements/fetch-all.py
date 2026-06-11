#!/usr/bin/env python3
"""
Fetch Medicare Rate Announcements from live CMS (2023+) and Wayback Machine (2015-2022).
Downloads the PDF/document for each year's announcement.

Usage: python3 fetch-all.py
"""
import urllib.request, urllib.error, ssl, os, time, json, re
from pathlib import Path

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

BASE_DIR = Path(__file__).parent
ARCHIVE_DIR = BASE_DIR / "archive"
ARCHIVE_DIR.mkdir(exist_ok=True)

# Live CMS URLs (verified 2023-2026)
LIVE_URLS = {
    2023: "https://www.cms.gov/newsroom/fact-sheets/2023-medicare-advantage-part-d-rate-announcement",
    2024: "https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/2024",
    2025: "https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/2025",
    2026: "https://www.cms.gov/medicare/payment/medicare-advantage-rates-statistics/announcements-and-documents/2026",
}

# Wayback CDX search for old URLs (2015-2022)
# The old fact sheet URL pattern
WAYBACK_PATTERNS = {
    2015: "cms.gov/newsroom/fact-sheets/2015-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2016: "cms.gov/newsroom/fact-sheets/2016-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2017: "cms.gov/newsroom/fact-sheets/2017-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2018: "cms.gov/newsroom/fact-sheets/2018-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2019: "cms.gov/newsroom/fact-sheets/2019-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2020: "cms.gov/newsroom/fact-sheets/2020-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2021: "cms.gov/newsroom/fact-sheets/2021-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
    2022: "cms.gov/newsroom/fact-sheets/2022-medicare-advantage-capitation-rates-and-part-d-payment-parameters",
}

def fetch_url(url, timeout=15):
    """Fetch a URL and return content."""
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        content = resp.read()
        content_type = resp.headers.get('Content-Type', '')
        return {'content': content, 'content_type': content_type, 'url': resp.url, 'status': resp.status}
    except urllib.error.HTTPError as e:
        return {'error': f'HTTP {e.code}', 'url': url}
    except Exception as e:
        return {'error': str(e)[:80], 'url': url}

def find_wayback_cdx(url, year, try_dates=None):
    """Search Wayback CDX for an archived version of a URL."""
    # Try to find the nearest snapshot in March-June of the announcement year
    if try_dates is None:
        try_dates = [
            f"{year}0301", f"{year}0401", f"{year}0501", f"{year}0601",
            f"{year+1}0101", f"{year-1}1101"
        ]
    
    for target in try_dates:
        try:
            cdx_url = f"https://web.archive.org/cdx/search/cdx?url={url}&output=json&limit=5&from={target}&to={target}"
            req = urllib.request.Request(cdx_url, headers={'User-Agent': 'Mozilla/5.0'})
            resp = urllib.request.urlopen(req, timeout=15, context=ctx)
            data = json.loads(resp.read())
            if data and len(data) > 1:
                # Return the closest snapshot
                return data[1][2], data[1][1]  # url, timestamp
        except:
            pass
    return None, None

def find_wayback_url(original_url, year):
    """Find a Wayback archived version of a URL."""
    try:
        # First try with wildcards to find any archived version
        wildcard = original_url.replace('https://', '').replace('http://', '')
        cdx_url = f"https://web.archive.org/cdx/search/cdx?url={wildcard}&output=json&limit=10&from={year}0101&to={year}1231"
        
        req = urllib.request.Request(cdx_url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=20, context=ctx)
        raw = resp.read().decode('utf-8', errors='ignore')
        
        if not raw or raw == '[]':
            return None
        
        data = json.loads(raw)
        if data and len(data) > 1:
            # Find a 200-status snapshot
            for row in data[1:]:
                if len(row) >= 4 and row[3] == 'text/html':
                    return f"https://web.archive.org/web/{row[1]}/{row[2]}", row[1]
            # Return the first one even if not HTML
            if len(data) > 1:
                return f"https://web.archive.org/web/{data[1][1]}/{data[1][2]}", data[1][1]
    except Exception as e:
        print(f"    CDX search failed: {e}")
    return None, None

def fetch_from_wayback(wayback_url, outfile, timeout=30):
    """Fetch from Wayback Machine and save."""
    try:
        req = urllib.request.Request(wayback_url, headers={'User-Agent': 'Mozilla/5.0'})
        resp = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        content = resp.read()
        with open(outfile, 'wb') as f:
            f.write(content)
        return len(content), resp.headers.get('Content-Type', '')
    except Exception as e:
        return None, str(e)[:80]

def save_html(content, outfile):
    """Save HTML content to file."""
    with open(outfile, 'wb') as f:
        f.write(content)
    return len(content)

def main():
    results = []
    
    # 1. Fetch live CMS pages (2023-2026)
    print("=== LIVE CMS (2023-2026) ===")
    for year, url in sorted(LIVE_URLS.items()):
        outfile = ARCHIVE_DIR / f"{year}-announcement.html"
        print(f"  Fetching {year}: {url}")
        result = fetch_url(url)
        if 'content' in result:
            size = save_html(result['content'], outfile)
            print(f"    ✓ Saved {size:,} bytes → {outfile}")
            results.append({'year': year, 'source': 'live_cms', 'url': url, 'file': str(outfile), 'size': size})
        else:
            print(f"    ✗ Failed: {result.get('error')}")
            results.append({'year': year, 'source': 'live_cms', 'url': url, 'error': result.get('error')})
        time.sleep(1)
    
    # 2. Search Wayback for old URLs (2015-2022)
    print("\n=== WAYBACK MACHINE (2015-2022) ===")
    for year, url_path in sorted(WAYBACK_PATTERNS.items()):
        print(f"  Searching {year}: {url_path}")
        
        wayback_url, timestamp = find_wayback_url(f"https://{url_path}", year)
        
        if wayback_url:
            print(f"    Found: {timestamp} → {wayback_url}")
            outfile = ARCHIVE_DIR / f"{year}-announcement-archive.html"
            size, ctype = fetch_from_wayback(wayback_url, outfile)
            if size:
                print(f"    ✓ Saved {size:,} bytes → {outfile}")
                results.append({'year': year, 'source': 'wayback', 'url': wayback_url, 'original': f'https://{url_path}', 'file': str(outfile), 'size': size, 'timestamp': timestamp})
            else:
                print(f"    ✗ Fetch failed: {ctype}")
                results.append({'year': year, 'source': 'wayback', 'url': wayback_url, 'original': f'https://{url_path}', 'error': ctype})
        else:
            print(f"    ✗ No Wayback archive found")
            results.append({'year': year, 'source': 'wayback', 'original': f'https://{url_path}', 'error': 'not archived'})
        time.sleep(2)
    
    # Save results
    report_file = BASE_DIR / "fetch-report.json"
    with open(report_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n=== DONE ===")
    print(f"Saved: {report_file}")
    print(f"Archive dir: {ARCHIVE_DIR}")
    
    live_count = sum(1 for r in results if 'size' in r and r.get('source') == 'live_cms')
    wayback_count = sum(1 for r in results if 'size' in r and r.get('source') == 'wayback')
    fail_count = sum(1 for r in results if 'error' in r)
    print(f"Live fetched: {live_count}/4")
    print(f"Wayback fetched: {wayback_count}/8")
    print(f"Failed: {fail_count}/12")

if __name__ == '__main__':
    main()