# lz77-compression

LZ77 in the original shape: at every position, look back up to `window` bytes for the longest match
against the next `lookahead` bytes and emit `(distance, length, next literal)`. A distance of zero means
no match, so the token is a plain literal. Decoding copies from the output as it goes, which is why a
distance of 1 with a length of 100 works and why the decoder has to copy byte by byte.

## Layout

```
lz77/codec.py       compress, decompress, token_bytes
tests/test_codec.py round trips, overlapping copies, incompressible data, malformed tokens
demo.py             four kinds of input, window size effects, the first tokens of a sentence
```

## Run it

```
python3 -m pytest -q
python3 demo.py
```

## Real output

```
  sample                 input  tokens  token bytes   ratio  round trip
  repeated sentence       1800     135          675    0.38        True
  log lines              10090     658         3290    0.33        True
  source code             2040     137          685    0.34        True
  random bytes            2000    1997         9985    4.99        True

a window that is too small loses the long matches
  window 16    tokens 452   bytes 2260   round trip True
  window 64    tokens 452   bytes 2260   round trip True
  window 512   tokens 441   bytes 2205   round trip True
  window 4096  tokens 315   bytes 1575   round trip True

first tokens of the repeated sentence
  (0, 0, 116)
  (0, 0, 104)
  (0, 0, 101)
  (0, 0, 32)
  (0, 0, 113)
  (0, 0, 117)
```

Tests:

```
.......                                                                  [100%]
7 passed in 0.01s
```

## What the numbers say

- Repetitive input compresses well: the repeated sentence goes from 1800 to 675 token bytes (0.38), the
  generated log lines from 10090 to 3290 (0.33), and duplicated source code from 2040 to 685 (0.34).
- Random bytes come out at 4.99x their size. Every byte needs a 5-byte token, so the format *expands*
  incompressible data. That is the honest number and the reason real formats add a Huffman stage.
- The window matters only when the repetition is far away: the window sweep on a 2000-byte file barely
  moves between 16 and 64 bytes, then drops from 2205 to 1575 bytes going to 4096, because the long match
  it needs is at a distance the small windows cannot see.
- The first tokens are all literals, which is what a format with no dictionary has to do: it must emit
  enough bytes before there is anything to point at.

## Limits

- The encoder is O(window x lookahead) per position with a linear scan for matches. It is fine for the
  kilobyte-sized inputs here and too slow for a megabyte.
- The token stream is fixed-width here (2+2+1 bytes) to keep the code readable. Real LZ77 implementations
  entropy-code the fields, which is where most of their compression comes from.
- One bug worth naming: the first version let a match run to the very end of the input and stored a
  literal of 0 to mean "nothing follows". A literal 0x00 is a real byte, so a round trip through random
  data failed. Every match token now gives back its last byte so it is always followed by a literal.
  The test that caught it is `test_round_trip_random_data`.
- No streaming: `compress` takes the whole buffer and returns a list of tuples. There is no file format,
  no framing and no integrity check.
