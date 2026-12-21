#!/usr/bin/env python3
"""
TCF (Transparency and Consent Framework) Vendor List Processor

Finds the most recent vendor-list.json and extracts domain information
for each vendor.
"""

import json
import re
from pathlib import Path
from collections import defaultdict
import tldextract


def get_tld(host):
    tld = tldextract.extract(host).top_domain_under_public_suffix
    return tld if tld else host


def find_latest_vendor_list():
    """Find the most recent vendor-list.json in archive/tcfv3."""
    tcf_dir = Path(__file__).parent.parent / "archive" / "tcfv3"

    if not tcf_dir.exists():
        print(f"Error: TCF directory not found at {tcf_dir}")
        return None

    # Find all vendor-list.json files in subdirectories
    json_files = list(tcf_dir.glob("*/vendor-list.json"))

    if not json_files:
        print("No vendor-list.json files found")
        return None

    # Sort by directory name (date) and return the latest
    json_files.sort(key=lambda p: p.parent.name, reverse=True)
    return json_files[0]


def extract_domains_from_url(url):
    """Extract domain from a URL string."""
    if not url:
        return set()

    domains = set()

    # Match URLs with http/https
    http_pattern = r"https?://([^/\s]+)"
    for match in re.finditer(http_pattern, url):
        domain = match.group(1).lower()
        domains.add(get_tld(domain))

    # Also check for plain URLs in privacy or legIntClaim fields
    # e.g., "https://example.com/privacy" or "https://example.com/privacy#section"
    domain_pattern = r"https?://([^/\s#]+)"
    for match in re.finditer(domain_pattern, url):
        domain = match.group(1).lower()
        domains.add(get_tld(domain))

    return domains


def process_vendor_list(json_path):
    """Process the TCF vendor list and extract domain information."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    vendors = data.get("vendors", {})

    print("=" * 80)
    print("TCF Vendor List - Domain Analysis")
    print(f"Source: {json_path}")
    print("=" * 80)
    print()

    # Track domains to vendors
    domain_to_vendors = defaultdict(list)

    for vendor_id, vendor_data in vendors.items():
        vendor_name = vendor_data.get("name", "Unknown")

        # Extract domains from URLs
        urls = vendor_data.get("urls", [])
        if isinstance(urls, list):
            for url_entry in urls:
                privacy_url = url_entry.get("privacy", "")
                if privacy_url:
                    domains = extract_domains_from_url(privacy_url)
                    for domain in domains:
                        domain_to_vendors[domain].append(
                            {
                                "id": vendor_id,
                                "name": vendor_name,
                                "url_type": "privacy",
                                "url": privacy_url,
                            }
                        )

                leg_int_url = url_entry.get("legIntClaim", "")
                if leg_int_url:
                    domains = extract_domains_from_url(leg_int_url)
                    for domain in domains:
                        domain_to_vendors[domain].append(
                            {
                                "id": vendor_id,
                                "name": vendor_name,
                                "url_type": "legitimate_interest",
                                "url": leg_int_url,
                            }
                        )

        # Also check deviceStorageDisclosureUrl
        storage_url = vendor_data.get("deviceStorageDisclosureUrl", "")
        if storage_url:
            domains = extract_domains_from_url(storage_url)
            for domain in domains:
                domain_to_vendors[domain].append(
                    {
                        "id": vendor_id,
                        "name": vendor_name,
                        "url_type": "device_storage",
                        "url": storage_url,
                    }
                )

    # Print summary
    print(f"Total vendors processed: {len(vendors)}")
    print(f"Unique domains found: {len(domain_to_vendors)}")
    print()

    # List domains and their associated vendors
    print("Domains and their associated vendors:")
    print("-" * 40)
    for domain, vendors_list in sorted(domain_to_vendors.items()):
        print(f"\n{domain}")
        for v in sorted(vendors_list, key=lambda x: x["id"]):
            print(f"  [{v['id']}] {v['name']} ({v['url_type']})")

    # Write output files for each domain
    output_dir = Path(__file__).parent.parent / "tmp" / "tcfv3"
    output_dir.mkdir(parents=True, exist_ok=True)

    for domain, vendors_list in domain_to_vendors.items():
        output_file = output_dir / domain
        with open(output_file, "w", encoding="utf-8") as f:
            for v in sorted(vendors_list, key=lambda x: x["id"]):
                f.write(f"{v['id']}:{v['url']}\n")

    print()
    print(f"Output files written to: {output_dir}")


def main():
    """Main entry point."""
    json_path = find_latest_vendor_list()
    if json_path is None:
        return

    process_vendor_list(json_path)


if __name__ == "__main__":
    main()
