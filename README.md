# Attachment File Handling Fix

## What changed

A bug in `PayloadRef.get_bytes()` caused the SDK to crash when attempting to
serialize attachments pointed at non-existent file paths. If the file could not
be opened, the method returned `None`, which later resulted in a `TypeError`
when code tried to measure the length of the payload.

The updated implementation:

* Wraps the file read in `capture_internal_exceptions()` to log internal errors
  without raising.
* Ensures that `get_bytes()` always returns a `bytes` object. If reading the
  file fails for any reason, it now falls back to `b""` instead of leaving
  `self.bytes` as `None`.

This guarantees that attachments with missing files are skipped gracefully and
that events can still be sent.

## Why this matters

Users expect the SDK to be resilient when attachments are provided but the
underlying file disappears or the path is incorrect. Previously, a missing
attachment would crash the SDK with a `TypeError: object of type 'NoneType' has
no len()'` during envelope serialization. The fix makes the behavior safe and
aligns with user expectations: the attachment is ignored and the event proceeds
as normal.

## How to verify

Run the provided test script:

```bash
python test_attachment_missing_file.py
```

All tests should pass, confirming the issue is resolved.
