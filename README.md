# Missing Attachment File Handling Fix

## What changed

- Updated `sentry_sdk/envelope.py` to safely handle missing attachment files when building envelopes.
- When `PayloadRef.get_bytes()` attempts to read a file that does not exist, it now falls back to an empty byte string (`b""`) instead of returning `None`.

## Why this is important

If an attachment path is missing, the SDK should not crash or raise an internal error during event/envelope serialization. Downstream code assumes `get_bytes()` returns `bytes`, so returning `None` leads to `TypeError: object of type 'NoneType' has no len()`.

With this fix, attachments referencing missing files are treated like empty attachments, allowing events to be captured normally.

## How to verify

Run the provided reproduction script:

```bash
python test_attachment_missing_file.py
```

All tests should pass and no crash should occur when attachments are missing.
