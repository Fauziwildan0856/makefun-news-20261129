#!/usr/bin/env python3
"""Entry program for the make.fun news-image-20261129 bounty.

The entry itself is a finished piece of artwork stored next to this
file as image.png. Running this program publishes that artwork as the
entry: it first proves the stored file is exactly the approved image
by checking its SHA-256 digest, then copies it byte-for-byte to
entry.png inside the output directory, and finally reads the written
file back to prove the copy is intact.

Only the Python standard library is used.
"""

import hashlib
import os
import shutil
import sys

# SHA-256 of the approved artwork for the 29 November 2026 edition.
EXPECTED_SHA256 = "8cd6eab799d4926878b5ac699017eee2ea6db4f7fce04a9c62b659f66bebd58b"

SOURCE_NAME = "image.png"
ENTRY_NAME = "entry.png"
CHUNK_SIZE = 64 * 1024


def sha256_of(path):
    """Return the hex SHA-256 digest of the file at path."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            block = handle.read(CHUNK_SIZE)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def fail(message):
    """Print an error message and exit non-zero."""
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        fail("source image not found next to main.py: " + source)

    actual = sha256_of(source)
    if actual != EXPECTED_SHA256:
        fail(
            "image.png hash mismatch: expected "
            + EXPECTED_SHA256
            + ", got "
            + actual
        )

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    target = os.path.join(output_dir, ENTRY_NAME)

    # Copy to a temporary file in the same directory first, verify it,
    # and only then move it into place, so an interrupted run can never
    # leave a partial or wrong file sitting at the entry path.
    temp_target = target + ".tmp"
    try:
        shutil.copyfile(source, temp_target)
    except OSError as exc:
        fail("could not copy image.png to the output directory: " + str(exc))

    written = sha256_of(temp_target)
    if written != EXPECTED_SHA256:
        try:
            os.remove(temp_target)
        except OSError:
            pass
        fail(
            "copied entry failed verification: expected "
            + EXPECTED_SHA256
            + ", got "
            + written
        )

    os.replace(temp_target, target)

    print("entry written to " + target)
    print("sha256 " + written)
    return 0


if __name__ == "__main__":
    sys.exit(main())
