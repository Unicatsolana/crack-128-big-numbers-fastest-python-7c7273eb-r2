# Test results

Python 3.13, `python3 -P -s main.py`, wall time including interpreter
start, best of 5-9 runs, on a throttled shared-CPU build machine (a
do-nothing program takes about 0.02 s; absolute times here run slower
than make.fun's graders, so entry 1 is timed beside entry 2 on
identical inputs). Cap per test: 0.75 s.

Correctness, all verified before timing:

- Kit grade-local (process driver): 4/4 examples passed, score 100,
  reproduced byte for byte on regrade.
- `_is_prime` against a sieve for every n below 200000: 0 mismatches.
  Against the proven 7-base Miller-Rabin set on 3000 random odd
  numbers below 2^62 and 1000 constructed semiprimes: 0 mismatches.
  16 published strong pseudoprimes and Carmichael numbers (2047,
  3215031751, 341550071728321, 3825123056546413051, 561, 41041, ...)
  all judged composite.
- Every timed case below also verified factor product, sorted order,
  and primality of each factor with an independent 7-base
  Miller-Rabin, plus byte-identical reruns (the rho seed is derived
  from the group modulus, so runs are deterministic). Edge cases
  covered: 2, 3, 4, duplicates, N=1, 2^61, 3^39, 999999937^2,
  (2^31-1)^2, 2^62-1, 2^62-57 (largest prime below 2^62), 2^61-1.

Timings, entry 2 vs entry 1 on identical inputs:

| case | n | entry 2 | entry 1 |
|---|---|---|---|
| kit ex1-brief | 3 | 0.029 s | 0.023 s |
| kit ex2-edges | 15 | 0.066 s | 0.065 s |
| kit p1-practice | 89 | 0.115 s | 0.061 s |
| kit p2-full | 128 | 0.065 s | 0.065 s |
| 5 semiprimes, both factors near 2^31 | 5 | 0.104 s | 0.102 s |
| 11 medium products | 11 | 0.092 s | 0.090 s |
| 128 primes near 2^62 | 128 | 0.035 s | 0.038 s |
| 128 uniform in [2, 2^62) | 128 | 0.104 s | 0.109 s |
| 128 hardest mix (5 hard + 11 medium + primes/uniform/small) | 128 | 0.198 s | 0.208 s |
| 128 small prime (10^3-10^9) x large prime | 128 | 0.039 s | 0.042 s |
| 128 products of 3 primes of 2^12-2^20 | 128 | 0.094 s | 0.079 s |
| 128 smooth numbers | 128 | 0.026 s | 0.025 s |

Single cases swing with rho seed luck (p1-practice is one such case:
its slowest number is a 31x31-bit semiprime where entry 1's seed
happens to collide early). The steadier comparison is in-process
`factor_all` over 4 seeds x 6 workload kinds (mix, triple,
small-x-large, uniform, mid-sized products, primes), interleaved:
entry 2 total 2302 ms vs entry 1 total 2531 ms, about 9% faster,
winning mix, mid-sized products and primes, losing triple products.

Against the cutoff: the house reference took 0.12-0.22 s per hidden
test on make.fun's graders. Entry 2's hardest local mix is 0.198 s
including interpreter start on a slower, throttled machine, inside
that band but 0.078 s above its low end; paid places are 3 of about
11807 submissions, so beating the reference band is necessary, not
sufficient. Entry 1's hardest mix was 0.487 s on its own heavier mix.
