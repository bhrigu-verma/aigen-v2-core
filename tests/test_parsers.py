"""Tests for JSON extraction parser."""

from aigen.parsers.json_extract import extract_json_array


def test_simple_array():
    text = '[{"a": 1}, {"b": 2}]'
    result = extract_json_array(text)
    assert len(result) == 2
    assert result[0]["a"] == 1


def test_fenced_json():
    text = """Here is the data:
```json
[{"name": "test"}]
```
Hope this helps!"""
    result = extract_json_array(text)
    assert len(result) == 1
    assert result[0]["name"] == "test"


def test_empty_input():
    assert extract_json_array("") == []
    assert extract_json_array(None) == []


def test_no_json():
    assert extract_json_array("just some text") == []


def test_malicious_wrapping():
    """Should find the array even in noisy text."""
    text = """Sure! Here's your data:

Some explanation...
[{"id": 1, "value": "hello"}]
And more text after."""
    result = extract_json_array(text)
    assert len(result) == 1
    assert result[0]["id"] == 1


def test_multiple_arrays_picks_largest():
    text = '[{"a":1}] and [{"b":2},{"c":3},{"d":4}]'
    result = extract_json_array(text)
    assert len(result) == 3
