import os
from math import gcd, isqrt

# table.bin: primorial of primes <= 30000 (5366 bytes), then product of
# primes in (30000, 100000] (12612 bytes). One batch gcd against the
# primorial strips every small factor of every input at once; the second
# product is read only when many composites remain.
_HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(_HERE, "table.bin"), "rb") as _f:
    _PRIMORIAL = int.from_bytes(_f.read(5366), "big")
    _CHUNK_AT = 5366

# lcm(1..800), the Pollard p-1 stage exponent.
_PMINUS1_EXP = 0xcb2051f8fbdf03caed6c894c8ea683e2f535f427797f380402ff6637862cc3af42434c08aeb03e903dcf38b6aa43338fb2a4a90e9500cd3e37640fa8d3f600f1f841884e47d106af86b757f0ebe3ed3c3606d80f0644e35e3a8c000c0e3897e320d88424b549a16f350da409808b9031b03527215a3ef7e1d94a9ea6b4420db5edd9faf557c8156c1f670108439600
_BASES64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_GROUP_BITS = 248
_BATCH = 128


def _mr(n, bases, d, s):
    for a in bases:
        a %= n
        if a == 0:
            bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
            return _mr(n, bases, d, s)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _jacobi(a, n):
    a %= n
    t = 1
    while a:
        while a % 2 == 0:
            a //= 2
            r = n % 8
            if r == 3 or r == 5:
                t = -t
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            t = -t
        a %= n
    return t if n == 1 else 0


def _is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    if n % 3 == 0:
        return n == 3
    if n < 2152302898747:
        # Tiered proven Miller-Rabin base sets.
        if n < 2047:
            bases = (2,)
        elif n < 1373653:
            bases = (2, 3)
        elif n < 9080191:
            bases = (31, 73)
        elif n < 4759123141:
            bases = (2, 7, 61)
        elif n < 1122004669633:
            bases = (2, 13, 23, 1662803)
        else:
            bases = (2, 3, 5, 7, 11)
        d = n - 1
        s = (d & -d).bit_length() - 1
        return _mr(n, bases, d >> s, s)
    # Baillie-PSW for the large range: strong Miller-Rabin base 2 plus a
    # strong Lucas test with Selfridge parameters. No counterexample
    # exists below 2^64 (verified against the complete list of base-2
    # strong pseudoprimes below 2^64), and it costs about one pow plus
    # a Lucas ladder instead of seven pows.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    x = pow(2, d, n)
    if x != 1 and x != n - 1:
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    r = isqrt(n)
    if r * r == n:
        return False
    D = 5
    sign = 1
    while True:
        j = _jacobi(sign * D, n)
        if j == -1:
            break
        if j == 0:
            return D == n
        D += 2
        sign = -sign
    D = sign * D
    Q = (1 - D) // 4
    dd = n + 1
    ss = (dd & -dd).bit_length() - 1
    dd >>= ss
    # Lucas sequences U_dd, V_dd for P=1, binary method.
    U = 1
    V = 1
    Qk = Q
    for bit in bin(dd)[3:]:
        U = U * V % n
        V = (V * V - 2 * Qk) % n
        Qk = Qk * Qk % n
        if bit == "1":
            U, V = U + V, D * U + V
            if U & 1:
                U += n
            U >>= 1
            if U >= n:
                U -= n
            if V & 1:
                V += n
            V = (V >> 1) % n
            Qk = Qk * Q % n
    if U == 0 or V == 0:
        return True
    for _ in range(ss - 1):
        V = (V * V - 2 * Qk) % n
        Qk = Qk * Qk % n
        if V == 0:
            return True
    return False


def _sieve(limit):
    bs = bytearray(b"\x01") * (limit + 1)
    bs[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if bs[i]:
            bs[i * i :: i] = b"\x00" * len(bs[i * i :: i])
    return [i for i in range(2, limit + 1) if bs[i]]


_PRIMES1000 = _sieve(1000)


def factor_all(nums):
    distinct = list(dict.fromkeys(nums))
    results = {x: [] for x in distinct}
    pending = {}  # composite n -> {owner x: count}

    def classify(n, owners):
        if n == 1:
            return
        if _is_prime(n):
            for owner, count in owners.items():
                results[owner].extend([n] * count)
        else:
            classify_composite(n, owners)

    def classify_composite(n, owners):
        r = isqrt(n)
        if r * r == n:
            classify(r, {o: c * 2 for o, c in owners.items()})
            return
        if n > 27000000000000:  # cube root above 30000: not stripped yet
            c = round(n ** (1.0 / 3.0))
            while (c + 1) * (c + 1) * (c + 1) <= n:
                c += 1
            while c * c * c > n:
                c -= 1
            if c * c * c == n:
                classify(c, {o: cnt * 3 for o, cnt in owners.items()})
                return
        slot = pending.get(n)
        if slot is None:
            pending[n] = dict(owners)
        else:
            for owner, count in owners.items():
                slot[owner] = slot.get(owner, 0) + count

    # Small factors via one primorial gcd per distinct input.
    xprod = 1
    for x in distinct:
        xprod *= x
    reduced = _PRIMORIAL % xprod
    for x in distinct:
        g = gcd(x, reduced % x)
        rem = x
        unresolved = False
        if g > 1:
            if g <= 30000 and _is_prime(g):
                while rem % g == 0:
                    rem //= g
                    results[x].append(g)
            else:
                gg = g
                for p in _PRIMES1000:
                    if p * p > gg:
                        break
                    if gg % p == 0:
                        while rem % p == 0:
                            rem //= p
                            results[x].append(p)
                        while gg % p == 0:
                            gg //= p
                        if gg == 1:
                            break
                if gg > 1:
                    if gg <= 30000 and _is_prime(gg):
                        while rem % gg == 0:
                            rem //= gg
                            results[x].append(gg)
                    else:
                        # rem still has a prime factor in (1000, 30000];
                        # it is known composite.
                        unresolved = True
        if rem == 1:
            continue
        if not unresolved and rem < 900000000:
            # No prime factor <= 30000 survives in rem, and a composite
            # rem would need two factors above 30000, product > 9e8.
            results[x].append(rem)
        elif unresolved:
            classify_composite(rem, {x: 1})
        else:
            classify(rem, {x: 1})

    # When many composites remain, one more batch gcd against the
    # product of primes in (30000, 100000] strips medium factors that
    # rho would otherwise spend hundreds of steps on. Factoring both
    # g and n//g gives the full factorization of n.
    if len(pending) >= 24:
        with open(os.path.join(_HERE, "table.bin"), "rb") as f:
            f.seek(_CHUNK_AT)
            chunk = int.from_bytes(f.read(), "big")
        items = list(pending.items())
        pending.clear()
        prod = 1
        for n, _owners in items:
            prod *= n
        red = chunk % prod
        for n, owners in items:
            g = gcd(n, red % n)
            if g == 1:
                classify_composite(n, owners)
            else:
                classify(g, owners)
                classify(n // g, owners)


    # Pollard-Brent on the remaining composites, grouped so each
    # group's modulus stays near _GROUP_BITS: one sequence modulo the
    # product of a group factors every member (CRT), and the modulus
    # shrinks as members split. A Pollard p-1 stage (one C pow per
    # group) runs first; it splits a member outright whenever its
    # smallest prime factor p has p-1 dividing lcm(1..800).
    def brent(items):
        modulus = 1
        for n, _owners in items:
            modulus *= n
        # The p-1 stage pays only for medium members: for a group
        # holding a near-2^62 composite the smallest factor is usually
        # too large for p-1 to be 800-smooth, and the pow is wasted.
        if max(n.bit_length() for n, _o in items) <= 57:
            g = gcd(pow(2, _PMINUS1_EXP, modulus) - 1, modulus)
        else:
            g = 1
        if 1 < g < modulus:
            remaining = []
            for n, owners in items:
                di = gcd(g, n)
                if di == 1 or di == n:
                    remaining.append([n, owners])
                else:
                    classify(di, owners)
                    classify(n // di, owners)
            items = remaining
        attempt = 0
        while items:
            modulus = 1
            for n, _owners in items:
                modulus *= n
            h = (modulus ^ (attempt * 0x9E3779B97F4A7C15)) & 0xFFFFFFFFFFFFFFFF
            h = ((h ^ (h >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
            h = ((h ^ (h >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
            h ^= h >> 31
            y = 2 + h % (modulus - 3)
            c = 1 + (h >> 20) % 1000003
            restart = False
            r = 32
            while items and not restart and r <= 1 << 18:
                x = y
                i = r
                while i >= 8:
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    y = (y * y + c) % modulus
                    i -= 8
                while i:
                    y = (y * y + c) % modulus
                    i -= 1
                k = 0
                while k < r and items and not restart:
                    ys = y
                    batch = _BATCH if r - k > _BATCH else r - k
                    q = 1
                    i = 0
                    while i + 8 <= batch:
                        q *= x - (y := (y * y + c) % modulus)
                        q *= x - (y := (y * y + c) % modulus)
                        q *= x - (y := (y * y + c) % modulus)
                        q = q * (x - (y := (y * y + c) % modulus)) % modulus
                        q *= x - (y := (y * y + c) % modulus)
                        q *= x - (y := (y * y + c) % modulus)
                        q *= x - (y := (y * y + c) % modulus)
                        q = q * (x - (y := (y * y + c) % modulus)) % modulus
                        i += 8
                    while i < batch:
                        y = (y * y + c) % modulus
                        q *= x - y
                        i += 1
                    bg = gcd(q, modulus)
                    if bg > 1:
                        # Backtrack in sub-chunks of 16: one gcd per
                        # sub-chunk, per-step gcd only inside the
                        # sub-chunk that contains a split.
                        yy = ys
                        pos = 0
                        while pos < batch and items and not restart and bg > 1:
                            cb = 16 if batch - pos > 16 else batch - pos
                            qc = 1
                            ytmp = yy
                            for _ in range(cb):
                                ytmp = (ytmp * ytmp + c) % modulus
                                qc *= x - ytmp
                                qc %= modulus
                            if gcd(qc, modulus) == 1:
                                yy = ytmp
                                pos += cb
                                continue
                            for _ in range(cb):
                                if not items:
                                    break
                                yy = (yy * yy + c) % modulus
                                d = gcd(x - yy, modulus)
                                if d > 1:
                                    remaining = []
                                    for n, owners in items:
                                        di = gcd(d, n)
                                        if di == 1:
                                            remaining.append([n, owners])
                                        elif di == n:
                                            remaining.append([n, owners])
                                            restart = True
                                        else:
                                            classify(di, owners)
                                            classify(n // di, owners)
                                    items = remaining
                                    if items:
                                        modulus = 1
                                        for n, _owners in items:
                                            modulus *= n
                                        x %= modulus
                                        y %= modulus
                                        yy %= modulus
                                        bg = gcd(bg, modulus)
                                    if restart or bg == 1:
                                        break
                            pos += cb
                    k += batch
                r *= 2
            attempt += 1

    while pending:
        items = [[n, owners] for n, owners in pending.items()]
        pending.clear()
        items.sort(key=lambda it: -it[0].bit_length())
        total_bits = sum(n.bit_length() for n, _o in items)
        ngroups = -(-total_bits // _GROUP_BITS)
        ngroups = max(ngroups, -(-len(items) // 8))
        ngroups = min(ngroups, len(items))
        groups = [[] for _ in range(ngroups)]
        group_bits = [0] * ngroups
        for item in items:
            gi = min(range(ngroups), key=lambda i: group_bits[i])
            groups[gi].append(item)
            group_bits[gi] += item[0].bit_length()
        for group in groups:
            if group:
                brent(group)

    return [sorted(results[x]) for x in nums]


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [n for n in os.listdir(indir) if n.endswith(".in")][0]
    with open(os.path.join(indir, name), "rb") as f:
        data = f.read().split()
    nums = list(map(int, data[1 : 1 + int(data[0])])) if data else []
    lines = [" ".join(map(str, factors)) for factors in factor_all(nums)]
    os.makedirs(outdir, exist_ok=True)
    outname = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(outdir, outname), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
