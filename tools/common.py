"""Common utility functions for project scripts."""

import re
from os.path import splitext


def to_escaped_name(filename):
    """Convert a filename to a safe, escaped name.

    - Replaces all non-alphanumeric characters in the name (before extension) with '-'
    - Converts all letters to lowercase
    - Replaces duplicate '-' with a single '-'
    - Removes any '-' at the beginning

    Args:
        filename: The filename to process (can include path)

    Returns:
        The processed filename with path preserved
    """
    name, ext = splitext(filename)

    # Replace all non-alphanumeric characters in `name` with '-'
    name = re.sub(r"[^a-zA-Z0-9]", "-", name)

    # Make all letters in `name` lower case
    name = name.lower()

    # Replace duplicate '-' in `name` with a single '-'
    name = re.sub(r"-+", "-", name)

    # Remove any '-' at the beginning of `name`
    name = name.lstrip("-")

    # Also lowercase the extension
    ext = ext.lower()

    result = name + ext if ext else name
    return result
