"""
Test script to verify that SDK gracefully handles missing attachment files.

When an attachment is added with a non-existent file path and an event is captured,
the SDK should not throw an internal error. Instead, it should continue working.
"""
import sys
import os

# Add the basecode folder to the path for testing
# (original script assumed a "main/basecode" layout; adjust to actual
# workspace structure so the local SDK is imported.)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "basecode"))

import sentry_sdk
from sentry_sdk.envelope import Envelope, Item, PayloadRef


def test_payload_ref_with_missing_file():
    """
    Test that PayloadRef.get_bytes() returns bytes (not None) when the file doesn't exist.
    This ensures downstream code can safely call len() on the result.
    """
    payload = PayloadRef(path="non_existent_file_12345.txt")
    result = payload.get_bytes()
    
    assert result is not None, (
        f"PayloadRef.get_bytes() returned None for missing file. "
        f"Expected empty bytes b'' or similar, but got None"
    )
    assert isinstance(result, bytes), (
        f"PayloadRef.get_bytes() should return bytes, got {type(result).__name__}"
    )
    
    # Should be able to call len() without TypeError
    length = len(result)
    assert isinstance(length, int), "len() should return an integer"
    
    print("PASS: PayloadRef handles missing file gracefully")


def test_item_serialize_with_missing_attachment():
    """
    Test that Item.serialize() doesn't crash when the underlying file is missing.
    """
    payload = PayloadRef(path="another_non_existent_file.txt")
    item = Item(
        payload=payload,
        type="attachment",
        filename="test.txt"
    )
    
    try:
        serialized = item.serialize()
        assert isinstance(serialized, bytes), "Serialization should return bytes"
        print("PASS: Item serialization handles missing attachment file gracefully")
    except TypeError as e:
        if "NoneType" in str(e):
            raise AssertionError(
                f"Item.serialize() failed with TypeError involving NoneType: {e}. "
                f"This indicates the missing file case is not handled gracefully."
            )
        raise


def test_envelope_with_missing_attachment():
    """
    Test that an envelope with a missing attachment file can be serialized.
    """
    envelope = Envelope()
    
    # Add a normal event
    envelope.add_event({"message": "test event"})
    
    # Add an attachment with a non-existent file
    payload = PayloadRef(path="definitely_does_not_exist.txt")
    item = Item(
        payload=payload,
        type="attachment",
        filename="missing.txt"
    )
    envelope.add_item(item)
    
    try:
        serialized = envelope.serialize()
        assert isinstance(serialized, bytes), "Envelope serialization should return bytes"
        print("PASS: Envelope with missing attachment file serializes gracefully")
    except TypeError as e:
        if "NoneType" in str(e):
            raise AssertionError(
                f"Envelope serialization failed with TypeError involving NoneType: {e}. "
                f"This indicates missing attachment files are not handled gracefully."
            )
        raise


def run_all_tests():
    """Run all tests and report results."""
    tests = [
        test_payload_ref_with_missing_file,
        test_item_serialize_with_missing_attachment,
        test_envelope_with_missing_attachment,
    ]
    
    passed = 0
    failed = 0
    
    print("=" * 60)
    print("Running attachment missing file handling tests...")
    print("=" * 60)
    
    for test in tests:
        test_name = test.__name__
        try:
            test()
            passed += 1
        except AssertionError as e:
            print(f"FAIL: {test_name}")
            print(f"  Error: {e}")
            failed += 1
        except Exception as e:
            print(f"FAIL: {test_name}")
            print(f"  Unexpected error: {type(e).__name__}: {e}")
            failed += 1
    
    print("=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed > 0:
        print("\nSome tests failed. The SDK does not gracefully handle missing attachment files.")
        sys.exit(1)
    else:
        print("\nAll tests passed! The SDK gracefully handles missing attachment files.")
        sys.exit(0)


if __name__ == "__main__":
    run_all_tests()
