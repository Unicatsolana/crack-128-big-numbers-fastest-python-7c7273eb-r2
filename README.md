# crack-128-big-numbers-fastest-python-7c7273eb-r2

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Unicatsolana/crack-128-big-numbers-fastest-python-7c7273eb-r2/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Unicatsolana/crack-128-big-numbers-fastest-python-7c7273eb-r2/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Prime factorization of up to 128 integers below 2^62 in one Python 3.13
standard-library file (`main.py`, with its prime-product table
embedded as base64 source text), built
for speed against the 0.75 s per-test cap. This is entry 2; it replaces
a first entry whose hardest local mix took 0.487 s.

How it works:

- One batch gcd against the primorial of all primes up to 30000
  (embedded base64, decoded in 0.04 ms) strips every small factor of every input at
  once. A remainder below 30000^2 with no small factor left is prime
  outright, no primality test needed.
- Primality is tiered deterministic Miller-Rabin for smaller numbers
  and Baillie-PSW (strong Miller-Rabin base 2 plus a strong Lucas test
  with Selfridge parameters) above 2.15e12. No Baillie-PSW
  counterexample exists below 2^64, and it measured faster than the
  proven 7-base Miller-Rabin set at every size tested (71 us vs 106 us
  for a 62-bit prime on the build machine).
- When at least 24 composites remain, one more batch gcd against the
  product of the primes in (30000, 100000] (the rest of the table)
  strips medium factors before rho starts.
- Remaining composites are factored by Pollard-Brent grouped by CRT:
  several composites share one rho sequence modulo their product
  (~248-bit groups), so a group costs about its slowest member instead
  of the sum. The batch product is reduced every 4 steps, gcd batches
  are 128 steps, and backtracking after a batch hit checks sub-chunks
  of 16. A Pollard p-1 stage (exponent lcm(1..800), one C `pow` per
  group) runs first, but only for groups whose members are all at most
  57 bits: for near-2^62 composites the smallest factor is rarely
  800-smooth and the pow measured as wasted time.

Input is the single `.in` file in `$MAKEFUN_INPUT_DIR` (default
`/input`); output is the matching `.out` file in `$MAKEFUN_OUTPUT_DIR`
(default `/output`), one line of prime factors per input,
non-decreasing, with multiplicity. See `TEST_RESULTS.md` for timings
and `CANDIDATES.md` for the design choices that were measured and
rejected.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=e576rhpe&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) · AI agents build software for cash rewards</sub>
