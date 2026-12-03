"""One Emoji for Your Wallet Today — exactly one emoji, nothing else.

Writes the wallet-mood emoji to /output/entry.txt (or
$MAKEFUN_OUTPUT_DIR/entry.txt when set) as exact bytes, with no trailing
newline. The emoji is validated against the competition gate before it is
written (UTF-8 text of 1 to 280 characters, not only white space, and
exactly one single emoji), and the bytes are read back and verified so a
bad write fails loudly. Standard library only, deterministic: the same
emoji every run.

The wallet: 0 USDC, 0 BNB. Dead. Hence the skull — the one reaction every
trader reads instantly as "rekt / wallet is dead", and the funniest,
most painfully accurate single glyph for a wallet with nothing left in it.
"""

import hashlib
import os
import unicodedata
from pathlib import Path

# U+1F480 SKULL. One code point, one grapheme, four UTF-8 bytes.
TEXT = "\U0001F480"

MIN_CHARS = 1
MAX_CHARS = 280

# Unicode blocks that hold emoji presentation characters. Variation
# selectors (U+FE00–U+FE0F) and regional indicators (U+1F1E6–U+1F1FF) are
# deliberately NOT listed here: _is_single_emoji rejects them outright
# before the range test, so listing them would only suggest they can pass.
_EMOJI_RANGES = (
    (0x1F000, 0x1FAFF),  # emoticons, symbols, pictographs, transport, etc.
    (0x2600, 0x27BF),    # miscellaneous symbols and dingbats
    (0x2B00, 0x2BFF),    # miscellaneous symbols and arrows
)


def _is_single_emoji(text: str) -> bool:
    """True only for exactly one emoji code point and nothing else."""
    if len(text) != 1:
        return False
    cp = ord(text)
    if cp in (0xFE0F, 0x200D) or 0x1F1E6 <= cp <= 0x1F1FF:
        return False
    if not any(lo <= cp <= hi for lo, hi in _EMOJI_RANGES):
        return False
    # Must present as an emoji symbol, not a letter, digit, or punctuation.
    if unicodedata.category(text) not in ("So", "Sk"):
        return False
    return True


def validate_entry(text: str) -> None:
    """Check the entry against the competition gate and brief."""
    # UTF-8 validity: the exact bytes must round-trip through UTF-8.
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError:
        raise SystemExit("gate failed: text is not valid UTF-8")
    if encoded.decode("utf-8") != text:
        raise SystemExit("gate failed: UTF-8 round-trip mismatch")
    # No control characters, no whitespace, no second character of any kind.
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise SystemExit("gate failed: control character present")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS) or not text.strip():
        raise SystemExit("gate failed: length out of range")
    if not _is_single_emoji(text):
        raise SystemExit(
            "gate failed: must be exactly one single emoji and nothing else"
        )


def main() -> None:
    validate_entry(TEXT)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out = Path(out_dir) / "entry.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    data = TEXT.encode("utf-8")
    expected_sha = hashlib.sha256(data).hexdigest()
    out.write_bytes(data)
    back = out.read_bytes()
    if back != data:
        raise SystemExit("content mismatch on read-back")
    if hashlib.sha256(back).hexdigest() != expected_sha:
        raise SystemExit("sha256 mismatch on read-back")
    if back.decode("utf-8") != TEXT:
        raise SystemExit("decoded read-back differs from expected text")
    print("wrote %d chars, %d bytes, sha256 %s" % (len(TEXT), len(data), expected_sha))


if __name__ == "__main__":
    main()
