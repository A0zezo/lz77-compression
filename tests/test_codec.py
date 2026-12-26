import random

import pytest

from lz77 import LZ77Error, compress, decompress, token_bytes


def test_round_trip_random_data():
    rng = random.Random(2)
    for _ in range(30):
        data = bytes(rng.randrange(4) for _ in range(rng.randrange(0, 200)))
        assert decompress(compress(data)) == data


def test_repetition_compresses():
    data = b"abcabcabcabcabcabcabcabc" * 20
    tokens = compress(data)
    assert decompress(tokens) == data
    assert len(tokens) < len(data) / 4


def test_no_repetition_is_all_literals():
    data = bytes(range(40))
    tokens = compress(data)
    assert all(distance == 0 and run == 0 for distance, run, _ in tokens)
    assert decompress(tokens) == data


def test_empty_input():
    assert compress(b"") == []
    assert decompress([]) == b""


def test_overlapping_copy():
    data = b"a" * 100
    tokens = compress(data)
    assert decompress(tokens) == data
    assert any(distance == 1 and run > 1 for distance, run, _ in tokens)


def test_token_bytes_counts_fixed_width():
    assert token_bytes([]) == 0
    assert token_bytes([(0, 0, 65)]) == 5


def test_errors():
    with pytest.raises(LZ77Error):
        decompress([(5, 3, 0)])
    with pytest.raises(LZ77Error):
        decompress([(1, 0, 65)])
    with pytest.raises(LZ77Error):
        decompress([(1, 2)])
    with pytest.raises(TypeError):
        compress("a string")
    with pytest.raises(ValueError):
        compress(b"abc", window=0)
