#!/usr/bin/env python3
"""
IAB Members HTML Parser

Parses the iab-members.html file from archive/ and prints each member
company name and domain.
"""

import re
from pathlib import Path

import tldextract


def extract_domain_from_url(url):
    """Extract the domain from a URL."""
    if not url:
        return ""

    # Match URLs with http/https
    http_pattern = r"https?://([^/\s]+)"
    match = re.search(http_pattern, url)
    if match:
        return match.group(1).lower()

    return url


def extract_name_from_url(url):
    """Extract a company name from a URL as a fallback when no alt text is present."""
    if not url:
        return ""

    # Remove protocol
    url = re.sub(r"^https?://", "", url)

    # Remove www. prefix
    url = re.sub(r"^www\.", "", url)

    # Split by dots and take the first part
    parts = url.split(".")
    if parts:
        name = parts[0].replace("-", " ").replace("_", " ").title()
        return name

    return ""


def parse_iab_members(html_path):
    """Parse the IAB members HTML file and return list of members."""
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    members = []

    # Find all company entries
    # Pattern: <a href=...><div class="company-spacer"><div class="company-name ..."><img alt="Company Name"></div></div></a>
    # Also handle entries with company-name div text or base64 images

    # Split by company-wrapper divs (handle various quote styles)
    wrapper_pattern = (
        r'<div class=["\x27][^"\x27]*company-wrapper[^"\x27]*["\x27][^>]*>.*?</div>'
    )

    for match in re.finditer(wrapper_pattern, content, re.DOTALL):
        wrapper = match.group(0)

        # Extract href from the <a> tag
        href_match = re.search(r'<a href=(["\x27]?)([^\x27">\s]+)\1', wrapper)
        href = href_match.group(2) if href_match else ""

        # Extract company name from img alt or from company-name div
        # Handle various quote styles for class attribute
        alt_match = re.search(r'<img[^>]+alt=(["\x27])([^\x27"]+)\1', wrapper)
        name_div_match = re.search(
            r'<div class=["\x27]?company-name["\x27]*>([^<]+)</div>', wrapper
        )

        name = ""
        if alt_match:
            name = alt_match.group(2)
        elif name_div_match:
            name = name_div_match.group(1).strip()
        else:
            # Fallback: extract name from URL
            name = extract_name_from_url(href)

        if name or href:
            domain = extract_domain_from_url(href)
            members.append({"name": name, "domain": domain, "url": href})

    return members


def write_member_files(members, output_dir):
    """Write a file for each member under the output directory."""
    output_dir.mkdir(parents=True, exist_ok=True)

    for member in members:
        # Use domain as filename
        filename = member["domain"]
        if not filename:
            continue

        output_file = output_dir / filename
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"{member['name']}\n")
            f.write(f"{member['url']}\n")


def main():
    """Main entry point."""
    html_path = Path(__file__).parent.parent / "archive" / "iab-members.html"

    if not html_path.exists():
        print(f"Error: IAB members file not found at {html_path}")
        return

    members = parse_iab_members(html_path)

    print(f"Found {len(members)} IAB members")
    print()

    # Write output files for each member
    output_dir = Path(__file__).parent.parent / "tmp" / "iab"
    write_member_files(members, output_dir)

    for member in members:
        name = member["name"] if member["name"] else "N/A"
        domain = member["domain"] if member["domain"] else "N/A"
        print(f"{name}: {domain}")

    print()
    print(f"Output files written to: {output_dir}")


if __name__ == "__main__":
    main()
