"""Test compress_list and decompress_list functions"""

import pytest
from metaflow.util import compress_list, decompress_list


def test_compress_empty_list():
    """compress_list([]) returns empty string"""
    assert compress_list([]) == ""


def test_decompress_empty_string():
    """decompress_list("") returns empty list - fixes issue #3017"""
    assert decompress_list("") == []


def test_round_trip_empty():
    """decompress(compress([])) == [] - the invariant that was broken"""
    assert decompress_list(compress_list([])) == []


def test_round_trip_single_item():
    """Round-trip for single item"""
    assert decompress_list(compress_list(["a"])) == ["a"]


def test_round_trip_multiple_items():
    """Round-trip for multiple items"""
    test_cases = [
        [],
        ["a"],
        ["a", "b"],
        ["x", "y", "z"],
    ]
    
    for case in test_cases:
        assert decompress_list(compress_list(case)) == case


def test_decompress_simple_list():
    """Test decompression of simple comma-separated list"""
    result = decompress_list("a,b,c")
    assert result == ["a", "b", "c"]

