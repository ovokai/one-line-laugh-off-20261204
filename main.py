#!/usr/bin/env python3
"""The One-Line Laugh-Off entry.

Writes a single original one-line joke to /output/entry.txt
(or $MAKEFUN_OUTPUT_DIR/entry.txt). Pure standard library.
"""

import os
import stat
import sys

# Step 1: The joke itself -- one original line, written for this entry.
# A domestic power reversal: the machines and the pet organise, the
# human is left out. The twist lands on the last word.
JOKE = (
    "My cat and my Roomba formed a union, and now I'm the only one "
    "in this house without representation."
)


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


# Step 2: Resolve the output directory from the environment.
# MAKEFUN_OUTPUT_DIR wins when set; otherwise the harness path /output.
def resolve_output_dir():
    """Return the absolute directory the entry must be written to."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return configured
    return "/output"


# Step 3: Validate the line against the sealed gate's rules.
# The gate requires UTF-8 text of 1 to 200 characters, not only
# whitespace, so check exactly that before writing anything.
def validate_line(line):
    """Check the joke is 1-200 characters and not only whitespace."""
    if not line or not line.strip():
        fail("joke is empty or only whitespace")
    if len(line) > 200:
        fail(f"joke is {len(line)} characters, over the 200 limit")
    line.encode("utf-8")  # raises if the text is not valid UTF-8
    return len(line)


# Step 4: Prepare the output directory without deleting anything.
# The directory may already exist (the harness creates /output); make
# it if needed and never remove its contents.
def prepare_output_dir(path):
    """Create the output directory if it does not exist yet."""
    os.makedirs(path, exist_ok=True)
    if not os.path.isdir(path):
        fail(f"output path is not a directory: {path}")


# Step 5: Write entry.txt in UTF-8 and set its permissions to 0644.
def write_entry(path, line):
    """Write the joke to entry.txt and chmod it 0644."""
    target = os.path.join(path, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line)
    os.chmod(target, 0o644)
    return target


# Step 6: Read the file back and confirm what landed on disk.
# A second, independent read guards against a partial or mangled write.
def verify_entry(target, line):
    """Re-read entry.txt and confirm it matches the joke exactly."""
    with open(target, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != line:
        fail("entry.txt on disk does not match the joke")
    mode = stat.S_IMODE(os.stat(target).st_mode)
    if mode != 0o644:
        fail(f"entry.txt permissions are {oct(mode)}, expected 0o644")
    return written


# Step 7: Run the steps in order and report the result.
def main():
    """Validate, write and verify the one-line entry."""
    length = validate_line(JOKE)
    output_dir = resolve_output_dir()
    prepare_output_dir(output_dir)
    target = write_entry(output_dir, JOKE)
    verify_entry(target, JOKE)
    print(f"wrote {target} ({length} characters)")
    print(JOKE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
