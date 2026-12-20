"""Unit tests for common.py utility functions."""

import pytest
from common import to_escaped_name


class TestToEscapedName:
    """Tests for the to_escaped function."""

    def test_simple_filename(self):
        """Test with a simple alphanumeric filename."""
        assert to_escaped_name("example.txt") == "example.txt"

    def test_filename_with_spaces(self):
        """Test that spaces are replaced with dashes."""
        assert to_escaped_name("my document.txt") == "my-document.txt"

    def test_filename_with_special_chars(self):
        """Test that special characters are replaced with dashes."""
        assert to_escaped_name("file@name#.txt") == "file-name-.txt"

    def test_lowercase_conversion(self):
        """Test that both name and extension are converted to lowercase."""
        assert to_escaped_name("MyFile.TXT") == "myfile.txt"

    def test_duplicate_dashes(self):
        """Test that duplicate dashes are collapsed to single dash."""
        assert to_escaped_name("file---name.txt") == "file-name.txt"

    def test_leading_dash_removed(self):
        """Test that leading dashes are removed."""
        assert to_escaped_name("---filename.txt") == "filename.txt"

    def test_path_with_dashes(self):
        """Test that paths with slashes are processed - slashes become dashes."""
        assert to_escaped_name("/path/to/MyFile.txt") == "path-to-myfile.txt"

    def test_no_extension(self):
        """Test filename without extension."""
        assert to_escaped_name("MyFile") == "myfile"

    def test_complex_filename(self):
        """Test a complex filename with multiple issues."""
        result = to_escaped_name("My@File  #Name  .txt")
        assert result == "my-file-name-.txt"

    def test_multiple_special_chars(self):
        """Test multiple consecutive special characters."""
        assert to_escaped_name("file!!!name.txt") == "file-name.txt"

    def test_begin_special_chars(self):
        """Test filename beginning with special characters."""
        assert to_escaped_name("(*filename.txt") == "filename.txt"

    def test_end_special_chars(self):
        """Test filename ending with special characters - trailing chars become dash."""
        assert to_escaped_name("filename!!.txt") == "filename-.txt"

    def test_end_special_char_no_extension(self):
        """Test filename ending with special character and no extension."""
        assert to_escaped_name("filename.") == "filename."

    def test_no_extension_complex(self):
        """Test complex filename without extension."""
        assert to_escaped_name("My@FileName") == "my-filename"

    def test_mixed_separators(self):
        """Test filename with multiple types of separators."""
        assert to_escaped_name("file_test-name.txt") == "file-test-name.txt"

    def test_underscore_converted_to_dash(self):
        """Test that underscores are converted to dashes."""
        assert to_escaped_name("file_name_.txt") == "file-name-.txt"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
