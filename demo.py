"""Compress repetitive text, source code and random bytes, and report what the format costs."""
import os
import random

from lz77 import compress, decompress, token_bytes

samples = {
    "repeated sentence": b"the quick brown fox jumps over the lazy dog. " * 40,
    "log lines": b"".join(b"2026-12-26T10:%02d:%02d INFO request id=%d status=200\n" % (i // 60, i % 60, i) for i in range(200)),
    "source code": b"def add(a, b):\n    return a + b\n\n\n" * 60,
    "random bytes": bytes(rng.randrange(256) for rng in [random.Random(7)] for _ in range(2000)),
}

print(f"  {'sample':<20} {'input':>7} {'tokens':>7} {'token bytes':>12} {'ratio':>7} {'round trip':>11}")
for label, data in samples.items():
    tokens = compress(data)
    size = token_bytes(tokens)
    ok = decompress(tokens) == data
    ratio = size / len(data) if data else 0
    print(f"  {label:<20} {len(data):>7} {len(tokens):>7} {size:>12} {ratio:>7.2f} {str(ok):>11}")

print()
print("a window that is too small loses the long matches")
text = b"".join(b"block-%03d " % i for i in range(200)) * 2
for window in (16, 64, 512, 4096):
    tokens = compress(text, window=window)
    print(f"  window {window:<5} tokens {len(tokens):<5} bytes {token_bytes(tokens):<6} round trip {decompress(tokens) == text}")

print()
print("first tokens of the repeated sentence")
for token in compress(samples["repeated sentence"])[:6]:
    print(f"  {token}")
