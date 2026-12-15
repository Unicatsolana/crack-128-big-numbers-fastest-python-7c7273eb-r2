# Design choices measured

All comparisons interleaved in one process over 4 seeds x 6 workload
kinds (128-number mix with 5 hard + 11 medium semiprimes, triple
products of 2^12-2^20 primes, small-x-large, uniform, 80 mid-sized
products, 128 large primes), median of rounds, unless noted. The
build machine is throttled, so only ratios are trusted.

Kept:

- Baillie-PSW above 2.15e12 instead of the proven 7-base
  Miller-Rabin set: 71 us vs 106 us per 62-bit prime, faster at
  40/48/56 bits too. A 2-base Miller-Rabin alone would be 26 us but
  is not proven in this range.
- CRT-grouped Pollard-Brent at ~248-bit group modulus. 124/150/186/
  220-bit groups measured 1-8% slower in total (more groups, more
  per-group overhead, less sharing); 310/372-bit were within noise
  of 248 but slower on triple products.
- Pollard p-1 stage, exponent lcm(1..800), one `pow` per group,
  only when every group member is at most 57 bits. Removing it
  entirely cost 18% on mid-sized products; running it for
  near-2^62 groups cost about 3% overall. Bound 400 was worse on
  mid-sized products, bound 1200 worse on triple products.
- Batch gcd against primes in (30000, 100000] when at least 24
  composites remain. Disabling it cost about 12% on triple products
  and small-x-large; threshold 8 was within noise of 24.
- Gcd batch 128 steps (64 and 192 within noise, 256 and 512 worse),
  batch product reduced every 4 steps instead of every 2 (about 1%),
  backtrack sub-chunks of 16 with the sub-chunk product reduced mod
  the group modulus each step (not reducing it cost about 1%).
- Remainder below 30000^2 after primorial stripping is prime
  outright, skipping the primality test.

Rejected:

- Stronger p-1 (lcm(1..2000) or a stage-2 style exponent with all
  primes up to 5000): the exponent grows past 7000 bits and one
  `pow` per group costs milliseconds, more than the rho time it
  saves at these factor sizes.
- Fermat scan for close factors: 32 steps only finds factor pairs
  within about 7e5 of each other near 2^31, a fraction of a percent
  of random semiprimes, and costs an isqrt chain per composite.
- Primorial stripping beyond 100000: the batch-gcd root reduction
  of a million-bit primorial against the input product costs more
  in naive big-int division than the rho steps it saves.
- Per-number rho (no CRT grouping): the Python loop is the cost, and
  grouping shares it; step cost grows slower than the sharing saves
  up to about 248-bit groups.
