#!/usr/bin/env python3
"""Unit tests for tcf.py."""

import pytest
from pathlib import Path
from unittest.mock import patch, MagicMock
import tldextract

from tcf import extract_domains_from_url, get_tld


class TestGetTld:
    """Tests for the get_tld function."""

    def test_simple_domain(self):
        """Test with a simple domain."""
        assert get_tld("example.com") == "example.com"

    def test_subdomain(self):
        """Test with a subdomain."""
        assert get_tld("www.example.com") == "example.com"

    def test_multi_level_tld(self):
        """Test with multi-level TLD like .co.uk."""
        result = get_tld("www.example.co.uk")
        assert result == "example.co.uk"

    def test_empty_string(self):
        """Test with empty string."""
        assert get_tld("") == ""


class TestExtractDomainsFromUrl:
    """Tests for the extract_domains_from_url function."""

    def test_basic_url(self):
        """Test with a basic URL."""
        result = extract_domains_from_url("https://example.com")
        assert "example.com" in result

    def test_url_with_path(self):
        """Test with a URL that has a path."""
        result = extract_domains_from_url("https://example.com/privacy")
        assert "example.com" in result

    def test_url_with_fragment(self):
        """Test with a URL that has a fragment."""
        result = extract_domains_from_url("https://example.com/privacy#section")
        assert "example.com" in result

    def test_empty_url(self):
        """Test with empty URL."""
        result = extract_domains_from_url("")
        assert result == set()

    def test_none_url(self):
        """Test with None URL."""
        result = extract_domains_from_url(None)
        assert result == set()

    def test_http_url(self):
        """Test with http URL."""
        result = extract_domains_from_url("http://example.com")
        assert "example.com" in result

    def test_url_with_port(self):
        """Test with URL that has a port."""
        result = extract_domains_from_url("https://example.com:8080/path")
        assert "example.com" in result


class TestToEscapedName:
    """Tests for the to_escaped function (renamed for internal use)."""

    def test_to_escaped_name(self):
        """Test to_escaped_name function from common.py."""
        from common import to_escaped_name

        assert to_escaped_name("example.com") == "example.com"
        assert to_escaped_name("my document.com") == "my-document.com"
        assert to_escaped_name("MyFile.TXT") == "myfile.txt"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
