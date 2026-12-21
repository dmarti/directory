#!/usr/bin/env python3
"""
IAB Members HTML Parser

Parses the iab-members.html file from archive/ and prints each member
company name and domain.
"""

import re
from pathlib import Path
from html.parser import HTMLParser

import tldextract


class IABMemberParser(HTMLParser):
    """Parser to extract IAB member companies from HTML."""

    def __init__(self):
        super().__init__()
        self.members = []
        self.current_member = None
        self.in_company_wrapper = False
        self.current_href = None

    def handle_starttag(self, tag, attrs):
        attrs_dict = dict(attrs)

        if tag == "a":
            # Check if this is a company link
            href = attrs_dict.get("href", "")
            if href and not href.startswith("http://browsehappy.com"):
                # Check if it's inside a company-wrapper or has company-name parent
                self.current_href = href

        if tag == "div":
            classes = attrs_dict.get("class", "")
            if "company-wrapper" in classes:
                self.in_company_wrapper = True

    def handle_endtag(self, tag):
        if tag == "div" and self.in_company_wrapper:
            self.in_company_wrapper = False
            if self.current_member:
                self.members.append(self.current_member)
                self.current_member = None
            self.current_href = None

    def handle_data(self, data):
        data = data.strip()
        if not data:
            return

        # Look for company name in img alt attribute context
        # This is handled by the data inside company-name divs with img alt
        if self.in_company_wrapper and self.current_href:
            # Check if this data is an alt text
            pass

    def handle_startendtag(self, tag, attrs):
        """Handle self-closing tags like <img>."""
        attrs_dict = dict(attrs)

        if tag == "img" and self.in_company_wrapper:
            alt = attrs_dict.get("alt", "")
            if alt:
                self.current_member = {"name": alt, "domain": self.current_href}


def extract_domain_from_url(url):
    """Extract the domain from a URL."""
    if not url:
        return ""

    # Try extracting TLD first
    extracted = tldextract.extract(url).top_domain_under_public_suffix
    if extracted and extracted != url:
        return extracted

    # Match URLs with http/https
    http_pattern = r"https?://([^/\s]+)"
    match = re.search(http_pattern, url)
    if match:
        return match.group(1).lower()

    return url


def parse_iab_members(html_path):
    """Parse the IAB members HTML file and return list of members."""
    with open(html_path, "r", encoding="utf-8") as f:
        content = f.read()

    members = []

    # Find all company entries
    # Pattern: <a href=...><div class="company-spacer"><div class="company-name ..."><img alt="Company Name"></div></div></a>
    # Also handle entries without img alt

    # Split by company-wrapper divs
    wrapper_pattern = (
        r'<div class="uk-width-1-[^"]*company-wrapper[^"]*"[^>]*>.*?</div>'
    )

    for match in re.finditer(wrapper_pattern, content, re.DOTALL):
        wrapper = match.group(0)

        # Extract href from the <a> tag
        href_match = re.search(r'<a href=(["\']?)([^"\'>\s]+)\1', wrapper)
        href = href_match.group(2) if href_match else ""

        # Extract company name from img alt or from company-name div
        alt_match = re.search(r'<img[^>]+alt=["\']([^"\']+)["\']', wrapper)
        name_div_match = re.search(
            r'<div class="company-name[^"]*">([^<]+)</div>', wrapper
        )

        if alt_match:
            name = alt_match.group(1)
        elif name_div_match:
            name = name_div_match.group(1).strip()
        else:
            name = ""

        if name or href:
            domain = extract_domain_from_url(href)
            members.append({"name": name, "domain": domain, "url": href})

    return members


def main():
    """Main entry point."""
    html_path = Path(__file__).parent.parent / "archive" / "iab-members.html"

    if not html_path.exists():
        print(f"Error: IAB members file not found at {html_path}")
        return

    members = parse_iab_members(html_path)

    print(f"Found {len(members)} IAB members")
    print()

    for member in members:
        name = member["name"] if member["name"] else "N/A"
        domain = member["domain"] if member["domain"] else "N/A"
        print(f"{name}: {domain}")


if __name__ == "__main__":
    main()
