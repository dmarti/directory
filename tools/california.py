#!/usr/bin/env python3
"""
California Data Broker Registry Processor

Reads the California Data Broker Registry CSV file and extracts domain information.
"""

import csv
from pathlib import Path
import re
from collections import defaultdict
import tldextract

from common import to_escaped_name


def read_california_file():
    """Read the CSV file from archive and process data broker information."""
    csv_path = (
        Path(__file__).parent.parent
        / "archive"
        / "California Data Broker Registry 2026.csv"
    )

    if not csv_path.exists():
        print(f"Error: CSV file not found at {csv_path}")
        return

    # Dictionary to track domains and their rows
    domain_to_brokers = defaultdict(list)

    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)

        for row in reader:
            # TODO Strip trailing colons from keys. For example, remove the
            # colon from the end of "Data broker name:"
            broker_name = row.get("Data broker name:", "").strip()
            broker_id = row.get("Broker ID", "").strip()
            dba = row.get("Doing Business As (DBA), if applicable:", "").strip()
            websites_field = row.get("Data broker primary website:", "").strip()
            privacy_policy_url = row.get(
                "Data broker's primary website that contains details on how consumers can exercise their CA Consumer Privacy rights:",
                "",
            ).strip()

            # Extract domains from the primary website field only (first occurrence)
            if websites_field:
                domains = extract_domains(websites_field)
                for domain in domains:
                    domain_to_brokers[domain].append(
                        {
                            "broker_id": broker_id,
                            "broker_name": broker_name,
                            "dba": dba,
                            "website": websites_field,
                            "privacy_policy_url": privacy_policy_url,
                            "row_data": row,
                        }
                    )

    # Print results
    print("=" * 80)
    print("California Data Broker Registry - Domain Analysis")
    print("=" * 80)
    print()

    # Group brokers by shared domains
    shared_domains = {d: bs for d, bs in domain_to_brokers.items() if len(bs) > 1}
    single_broker_domains = {
        d: bs for d, bs in domain_to_brokers.items() if len(bs) == 1
    }

    # Write output files for domains found in only one data broker
    tmp_dir = Path(__file__).parent.parent / "tmp" / "california"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    for domain, brokers in single_broker_domains.items():
        output_file = tmp_dir / to_escaped_name(domain)
        with open(output_file, "w", encoding="utf-8") as f:
            entry = brokers[0]
            for key, value in entry["row_data"].items():
                # TODO Replace <>& characters in value with HTML entities. Replace newline characters with <br>
                if value and value.strip():
                    f.write(f"{key}: {value.strip()}\n")

    if shared_domains:
        print(
            f"\nFound {len(shared_domains)} domain(s) mentioned in multiple data broker rows:"
        )
        print()
        # Sort by Broker ID
        for domain, brokers in sorted(shared_domains.items()):
            print(f"## Domain: {domain}")
            print()
            for entry in sorted(brokers, key=lambda x: x["broker_id"]):
                print(f"**Broker ID:** {entry['broker_id']}")
                print(f"**Broker Name:** {entry['broker_name']}")
                if entry["dba"]:
                    print(f"**DBA:** {entry['dba']}")
                if entry["privacy_policy_url"]:
                    print(f"**Privacy Policy:** {entry['privacy_policy_url']}")
                print()
    else:
        print("No domains were found in multiple data broker rows.")

    # Write output files for domains found in only one data broker (summary only)
    for domain, brokers in single_broker_domains.items():
        print(
            f"\nWritten single-broker domain file: tmp/california/{to_escaped_name(domain)}"
        )

    # Summary statistics
    print("\n" + "=" * 80)
    print("Summary Statistics")
    print("=" * 80)
    total_brokers = sum(len(bs) for bs in domain_to_brokers.values())
    unique_domains = len(domain_to_brokers)
    print(f"Total data brokers processed: {total_brokers}")
    print(f"Unique domains found: {unique_domains}")
    print(f"Domains shared across brokers: {len(shared_domains)}")
    print(f"Domains found in single broker: {len(single_broker_domains)}")


def extract_domains(text):
    """Extract domain names from a text field."""
    if not text:
        return set()

    domains = set()

    # Handle semicolon-separated lists (e.g., multiple websites)
    # Each part should be a full URL or domain
    if ";" in text:
        for part in text.split(";"):
            domains.update(extract_domains(part.strip()))
        return domains

    # Handle comma-separated lists in URLs field
    if "," in text and len(text.split(",")) > 1:
        for part in text.split(","):
            domains.update(extract_domains(part.strip()))
        return domains

    text = text.strip()
    if not text:
        return domains

    # Find URLs with http/https - extract the full domain
    http_pattern = r"https?://([^/\s]+)"
    for match in re.finditer(http_pattern, text):
        domain = match.group(1).lower()
        domain = tldextract.extract(domain).top_domain_under_public_suffix
        if domain:
            domains.add(domain)

    # For plain domains (without http/https), extract the domain
    # Only match complete domains, not substrings within other domains
    domain_pattern = r"\b([a-zA-Z0-9](?:[a-zA-Z0-9-]+\.)*[a-zA-Z]{2,}\.[a-zA-Z]{2,})\b"
    for match in re.finditer(domain_pattern, text):
        potential_domain = match.group(1).lower()
        # Skip common false positives
        if potential_domain in ["www", "co", "com", "org", "net", "io", "ai"]:
            continue
        # Get the top-level domain, if present, without "www" or other hostnames
        potential_domain = tldextract.extract(potential_domain).top_domain_under_public_suffix
        if potential_domain:
            domains.add(potential_domain)

    return domains


if __name__ == "__main__":
    read_california_file()
