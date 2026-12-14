"""One line about daily life with an AI assistant.

The joke lives in a very specific, very recognisable moment: the
assistant says sorry, and the apology turns out to be a receipt.
It concedes the point in the first clause, then quietly wins the
argument in the second one, with citations. Anyone who has ever
been politely corrected by a chatbot has lived this scene, usually
while losing an argument they were sure they had already won.

The program is deliberately tiny and deterministic. It builds the
line from two halves, checks the competition cap itself, and
writes the result as UTF-8 bytes to entry.txt inside whatever
output directory the harness hands over. No clock, no randomness,
no network: the same bytes come out on every single run.
"""

import os

# First half: the concession. The assistant sounds humble here,
# which is exactly what makes the second half sting.
CONCESSION = "My assistant apologized for being wrong,"

# Second half: the reversal. Three sources is the detail that
# sells it -- one source is a correction, three is a verdict.
REVERSAL = "then cited three sources proving I was."

# The competition caps the entry at 140 characters, so the cap is
# named here and enforced below instead of trusted blindly.
MAX_CHARACTERS = 140


def build_line():
    """Join the two halves into the single finished line."""
    line = CONCESSION + " " + REVERSAL
    # Collapse any accidental double spacing so the output stays
    # exactly one clean line no matter how the halves are edited.
    line = " ".join(line.split())
    return line


def check_line(line):
    """Refuse to emit anything the gate would reject."""
    if not line.strip():
        raise ValueError("entry line must not be blank")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARACTERS:
        raise ValueError("entry line exceeds the character cap")
    # The gate counts characters, not bytes, so measure the text
    # itself; encoding happens later, at write time.
    if len(line.encode("utf-8")) < len(line):
        raise ValueError("entry line failed its encoding sanity check")
    return line


def output_path():
    """Resolve entry.txt inside the harness output directory."""
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(directory, "entry.txt")


def write_entry(line):
    """Write the line as raw UTF-8 bytes with readable permissions."""
    path = output_path()
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    payload = (line + "\n").encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(payload)
    os.chmod(path, 0o644)
    return path


def main():
    # Build, validate, then write: validation always runs before
    # any file is touched, so a bad edit can never ship silently.
    line = check_line(build_line())
    write_entry(line)
    print(line)
    return line


if __name__ == "__main__":
    main()
