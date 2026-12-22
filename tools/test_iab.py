#!/usr/bin/env python3
"""Unit tests for iab.py."""

import pytest
from pathlib import Path
import tempfile
import os

from iab import (
    extract_domain_from_url,
    parse_iab_members,
    extract_name_from_url,
    write_member_files,
)


class TestExtractDomainFromUrl:
    """Tests for the extract_domain_from_url function."""

    def test_https_url(self):
        """Test with HTTPS URL."""
        result = extract_domain_from_url("https://www.example.com")
        assert result == "www.example.com"

    def test_http_url(self):
        """Test with HTTP URL."""
        result = extract_domain_from_url("http://example.com")
        assert result == "example.com"

    def test_url_with_path(self):
        """Test with URL that has a path."""
        result = extract_domain_from_url("https://example.com/some/path")
        assert result == "example.com"

    def test_url_with_port(self):
        """Test with URL that has a port."""
        result = extract_domain_from_url("https://example.com:8080/path")
        assert result == "example.com:8080"

    def test_empty_url(self):
        """Test with empty URL."""
        result = extract_domain_from_url("")
        assert result == ""

    def test_none_url(self):
        """Test with None URL."""
        result = extract_domain_from_url(None)
        assert result == ""

    def test_url_with_query(self):
        """Test with URL that has query parameters."""
        result = extract_domain_from_url("https://example.com/search?q=test")
        assert result == "example.com"

    def test_relative_url(self):
        """Test with relative URL."""
        result = extract_domain_from_url("/path/to/page")
        assert result == "/path/to/page"


class TestExtractNameFromUrl:
    """Tests for the extract_name_from_url function."""

    def test_extract_name_from_simple_url(self):
        """Test with a simple URL."""
        result = extract_name_from_url("https://example.com")
        assert result == "Example"

    def test_extract_name_from_url_with_subdomain(self):
        """Test with a URL that has a subdomain."""
        result = extract_name_from_url("https://abcnews.go.com")
        assert result == "Abcnews"

    def test_extract_name_from_www_url(self):
        """Test with www prefix."""
        result = extract_name_from_url("https://www.example.com")
        assert result == "Example"

    def test_extract_name_with_hyphen(self):
        """Test with hyphenated domain."""
        result = extract_name_from_url("https://my-company.com")
        assert result == "My Company"

    def test_extract_name_empty_url(self):
        """Test with empty URL."""
        result = extract_name_from_url("")
        assert result == ""


class TestWriteMemberFiles:
    """Tests for the write_member_files function."""

    def test_write_single_member_file(self):
        """Test writing a single member file."""
        members = [
            {
                "name": "Example Corp",
                "domain": "example.com",
                "url": "https://example.com",
            }
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "iab"
            write_member_files(members, output_dir)

            # Check file was created
            output_file = output_dir / "example.com"
            assert output_file.exists()

            # Check file contents
            content = output_file.read_text()
            assert "Example Corp" in content
            assert "https://example.com" in content

    def test_write_multiple_member_files(self):
        """Test writing multiple member files."""
        members = [
            {
                "name": "Company One",
                "domain": "company1.com",
                "url": "https://company1.com",
            },
            {
                "name": "Company Two",
                "domain": "company2.com",
                "url": "https://company2.com",
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "iab"
            write_member_files(members, output_dir)

            # Check both files were created
            assert (output_dir / "company1.com").exists()
            assert (output_dir / "company2.com").exists()

            # Check file contents
            content1 = (output_dir / "company1.com").read_text()
            assert "Company One" in content1

            content2 = (output_dir / "company2.com").read_text()
            assert "Company Two" in content2

    def test_write_member_files_skip_empty_domain(self):
        """Test that members with empty domain are skipped."""
        members = [
            {"name": "No Domain", "domain": "", "url": ""},
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_dir = Path(tmpdir) / "iab"
            write_member_files(members, output_dir)

            # No files should be created
            assert len(list(output_dir.iterdir())) == 0


class TestParseIabMembers:
    """Tests for the parse_iab_members function."""

    def test_parse_sample_html(self):
        """Test parsing a sample HTML file."""
        sample_html = """
        <html>
        <body>
        <div class="uk-width-1-2 uk-width-1-4@m uk-width-1-6@l company-wrapper">
            <a href=https://www.example.com target=_blank>
                <div class="company-spacer">
                    <div class="company-name company-logo">
                        <img alt="Example Company">
                    </div>
                </div>
            </a>
        </div>
        </body>
        </html>
        """
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(sample_html)
            temp_path = f.name

        try:
            members = parse_iab_members(temp_path)
            assert len(members) == 1
            assert members[0]["name"] == "Example Company"
            assert members[0]["domain"] == "www.example.com"
        finally:
            os.unlink(temp_path)

    def test_parse_empty_html(self):
        """Test parsing empty HTML file."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write("<html><body></body></html>")
            temp_path = f.name

        try:
            members = parse_iab_members(temp_path)
            assert len(members) == 0
        finally:
            os.unlink(temp_path)

    def test_parse_company_without_img_alt(self):
        """Test parsing company entry without img alt attribute."""
        sample_html = """
        <html>
        <body>
        <div class="uk-width-1-2 company-wrapper">
            <a href=http://www.test.com target=_blank>
                <div class="company-spacer">
                    <div class="company-name">Test Company</div>
                </div>
            </a>
        </div>
        </body>
        </html>
        """
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(sample_html)
            temp_path = f.name

        try:
            members = parse_iab_members(temp_path)
            assert len(members) == 1
            assert members[0]["name"] == "Test Company"
            assert members[0]["domain"] == "www.test.com"
        finally:
            os.unlink(temp_path)

    def test_parse_multiple_companies(self):
        """Test parsing multiple company entries."""
        sample_html = """
        <html>
        <body>
        <div class="uk-width-1-2 company-wrapper">
            <a href=https://www.company1.com>
                <div class="company-name company-logo">
                    <img alt="Company One">
                </div>
            </a>
        </div>
        <div class="uk-width-1-2 company-wrapper">
            <a href=https://www.company2.com>
                <div class="company-name company-logo">
                    <img alt="Company Two">
                </div>
            </a>
        </div>
        </body>
        </html>
        """
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(sample_html)
            temp_path = f.name

        try:
            members = parse_iab_members(temp_path)
            assert len(members) == 2
            assert members[0]["name"] == "Company One"
            assert members[1]["name"] == "Company Two"
        finally:
            os.unlink(temp_path)

    def test_parse_company_with_only_base64_image(self):
        """Test parsing company with base64 image (no alt text)."""
        sample_html = """
        <html>
        <body>
        <div class="uk-width-1-2 company-wrapper">
            <a href=https://www.33across.com>
                <div class="company-spacer">
                    <div class="company-name company-logo">
                        <img src="data:image/png;base64,abc123">
                    </div>
                </div>
            </a>
        </div>
        </body>
        </html>
        """
        with tempfile.NamedTemporaryFile(mode="w", suffix=".html", delete=False) as f:
            f.write(sample_html)
            temp_path = f.name

        try:
            members = parse_iab_members(temp_path)
            assert len(members) == 1
            assert members[0]["name"] == "33Across"
            assert members[0]["domain"] == "www.33across.com"
        finally:
            os.unlink(temp_path)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
