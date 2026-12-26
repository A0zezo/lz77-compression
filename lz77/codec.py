"""LZ77 compression: replace repeated substrings with a backwards reference.

At each position the encoder looks in the previous `window` bytes for the longest match against the next
`lookahead` bytes and emits (distance, length, next literal). A distance of zero means no match, so the
next byte is a literal. Decoding copies from the output as it goes, which is why overlapping copies work
and why the decoder must copy byte by byte rather than slicing once.
"""
from __future__ import annotations

import struct

_MARKER = struct.Struct(">HHB")


class LZ77Error(ValueError):
    pass


def compress(data: bytes, window: int = 4096, lookahead: int = 18):
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("compress takes bytes")
    if window < 1 or lookahead < 1:
        raise ValueError("window and lookahead must be positive")
    payload = bytes(data)
    tokens = []
    position = 0
    length = len(payload)
    while position < length:
        best_distance = 0
        best_length = 0
        start = max(0, position - window)
        limit = min(lookahead, length - position)
        for candidate in range(start, position):
            matched = 0
            while matched < limit and payload[candidate + matched] == payload[position + matched]:
                matched += 1
            if matched > best_length:
                best_length = matched
                best_distance = position - candidate
                if best_length == limit:
                    break
        if best_length >= 3 and position + best_length == length:
            # every match token is followed by a literal, so give back the last byte of a match that
            # reaches the end of the input; otherwise the decoder cannot tell "no literal" from a 0x00
            best_length -= 1
        if best_length >= 3:
            tokens.append((best_distance, best_length, payload[position + best_length]))
            position += best_length + 1
        else:
            tokens.append((0, 0, payload[position]))
            position += 1
    return tokens


def decompress(tokens) -> bytes:
    out = bytearray()
    for token in tokens:
        if len(token) != 3:
            raise LZ77Error("each token is (distance, length, next byte)")
        distance, run, next_byte = token
        if distance == 0 and run == 0:
            out.append(next_byte)
            continue
        if distance == 0 or distance > len(out):
            raise LZ77Error(f"distance {distance} reaches before the start of the output")
        if run < 1:
            raise LZ77Error("a match must have a positive length")
        start = len(out) - distance
        for index in range(run):
            out.append(out[start + index])
        out.append(next_byte)
    return bytes(out)


def token_bytes(tokens) -> int:
    """How many bytes the token stream would take with fixed-width fields."""
    return len(tokens) * _MARKER.size
