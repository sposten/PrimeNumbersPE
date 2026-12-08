#!/usr/bin/env python3
"""PrimeHunter: The Running Project Toolkit for
The "Pro Enough" Guide to Prime Numbers.

Pure Python 3 standard library — zero external dependencies.

Run directly to execute the full verification suite and Part 5 benchmarks:
    python3 code/prime_hunter.py
"""
from __future__ import annotations

import math
import secrets
import time
from typing import Iterator

# Deterministic Miller-Rabin bases for all 64-bit unsigned integers (n < 2^64).
# Proven by Jim Sinclair (2011).
MR_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

# Small primes used for fast pre-filtering in cryptographic generation.
SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67,
    71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
    151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229,
    233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293,
)


# ---------------------------------------------------------------------------
# §25: Sieve of Eratosthenes & Cache-Friendly Segmented Sieve
# ---------------------------------------------------------------------------

def sieve_simple(limit: int) -> list[int]:
    """Return all primes <= limit using an odd-only Sieve of Eratosthenes."""
    if limit < 2:
        return []
    if limit == 2:
        return [2]

    # Index i represents the odd integer (2*i + 1).
    size = (limit // 2) + 1
    is_prime = bytearray(b"\x01") * size
    is_prime[0] = 0  # 1 is not prime

    root = math.isqrt(limit)
    for p in range(3, root + 1, 2):
        if is_prime[p >> 1]:
            start = (p * p) >> 1
            is_prime[start::p] = bytearray(len(is_prime[start::p]))

    primes = [2]
    primes.extend(2 * i + 1 for i in range(1, size) if is_prime[i] and 2 * i + 1 <= limit)
    return primes


def segmented_sieve(limit: int, segment_size: int = 32768) -> Iterator[int]:
    """Yield all primes <= limit using a cache-friendly segmented sieve.

    Memory usage is O(sqrt(limit) + segment_size), fitting comfortably in
    CPU L1/L2 cache even when limit reaches 10^8 or higher.
    """
    if limit < 2:
        return
    yield 2
    if limit < 3:
        return

    root = math.isqrt(limit)
    base_primes = [p for p in sieve_simple(root) if p > 2]

    # Process odd integers in chunks of segment_size odd numbers (2*segment_size span).
    low = 3
    while low <= limit:
        high = min(low + 2 * segment_size - 2, limit)
        if high % 2 == 0:
            high -= 1
        if low > high:
            break

        count = ((high - low) // 2) + 1
        seg = bytearray(b"\x01") * count

        for p in base_primes:
            # First odd multiple of p >= max(p*p, low)
            start = p * p
            if start < low:
                rem = low % p
                start = low if rem == 0 else low + (p - rem)
                if start % 2 == 0:
                    start += p
            if start > high:
                continue
            offset = (start - low) >> 1
            seg[offset::p] = bytearray(((count - 1 - offset) // p) + 1)

        for idx, flag in enumerate(seg):
            if flag:
                yield low + 2 * idx

        low = high + 2


def count_primes_segmented(limit: int, segment_size: int = 32768) -> int:
    """Count primes <= limit without storing the full list in RAM."""
    if limit < 2:
        return 0
    if limit == 2:
        return 1

    root = math.isqrt(limit)
    base_primes = [p for p in sieve_simple(root) if p > 2]
    total = 1  # account for 2

    low = 3
    while low <= limit:
        high = min(low + 2 * segment_size - 2, limit)
        if high % 2 == 0:
            high -= 1
        if low > high:
            break

        count = ((high - low) // 2) + 1
        seg = bytearray(b"\x01") * count

        for p in base_primes:
            start = p * p
            if start < low:
                rem = low % p
                start = low if rem == 0 else low + (p - rem)
                if start % 2 == 0:
                    start += p
            if start > high:
                continue
            offset = (start - low) >> 1
            seg[offset::p] = bytearray(((count - 1 - offset) // p) + 1)

        total += sum(seg)
        low = high + 2

    return total


# ---------------------------------------------------------------------------
# §26: Mersenne Trial-Factor Pre-Screener (q = 2kp + 1, q ≡ ±1 mod 8)
# ---------------------------------------------------------------------------

def mersenne_trial_factor(p: int, k_limit: int = 50000) -> int | None:
    """Search for a small factor q = 2*k*p + 1 of M_p = 2^p - 1.

    Uses Euler's theorem on Mersenne divisors:
      1. Every prime divisor q of 2^p - 1 (for odd prime p) satisfies q ≡ 1 (mod 2p).
      2. Every prime divisor satisfies q ≡ 1 or 7 (mod 8), because 2 is a
         quadratic residue modulo q.

    Returns the smallest factor found up to k_limit, or None if none found.
    """
    if p <= 2:
        return None
    max_q = math.isqrt((1 << p) - 1) if p <= 256 else None
    step = 2 * p
    for k in range(1, k_limit + 1):
        q = k * step + 1
        if max_q is not None and q > max_q:
            break
        if max_q is None and (q.bit_length() * 2 - 2) > p:
            break
        mod8 = q & 7
        if mod8 != 1 and mod8 != 7:
            continue
        # Quick small-prime filter before modular exponentiation
        if q > 7 and (q % 3 == 0 or q % 5 == 0 or q % 7 == 0):
            continue
        if pow(2, p, q) == 1:
            return q
    return None


# ---------------------------------------------------------------------------
# §27: Deterministic 64-Bit & Probabilistic Arbitrary-Size Miller-Rabin
# ---------------------------------------------------------------------------

def _miller_rabin_witness(a: int, d: int, s: int, n: int) -> bool:
    """Return True if 'a' is a Miller-Rabin witness proving n is composite."""
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return False
    for _ in range(s - 1):
        x = (x * x) % n
        if x == n - 1:
            return False
    return True


def is_prime_64(n: int) -> bool:
    """Deterministic primality test for any integer 0 <= n < 2^64."""
    if n < 2:
        return False
    for sp in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == sp:
            return True
        if n % sp == 0:
            return False
    if n >= (1 << 64):
        raise ValueError("is_prime_64 only guarantees determinism for n < 2^64")

    # Write n - 1 = d * 2^s with d odd
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s

    for a in MR_BASES_64:
        a_mod = a % n
        if a_mod == 0:
            continue
        if _miller_rabin_witness(a_mod, d, s, n):
            return False
    return True


def is_probable_prime(n: int, rounds: int = 40) -> bool:
    """Miller-Rabin probable primality test for arbitrarily large integers.

    With 40 independent random bases, a composite passes with probability
    at most 4^(-40) = 2^(-80) < 10^(-24).
    """
    if n < 2:
        return False
    if n < (1 << 64):
        return is_prime_64(n)
    for sp in SMALL_PRIMES:
        if n % sp == 0:
            return n == sp

    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s

    for _ in range(rounds):
        a = secrets.randbelow(n - 3) + 2
        if _miller_rabin_witness(a, d, s, n):
            return False
    return True


# ---------------------------------------------------------------------------
# §28: Lucas-Lehmer Mersenne Primality Test & Multi-Stage Hunter
# ---------------------------------------------------------------------------

def lucas_lehmer(p: int) -> bool:
    """Return True iff M_p = 2^p - 1 is prime, assuming p >= 2 is prime.

    Uses the fast Mersenne modulo trick:
        x mod (2^p - 1) == (x & M) + (x >> p)  (with one conditional subtract).
    """
    if p == 2:
        return True
    if not is_prime_64(p):
        return False

    m = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        sq = s * s
        # Fast reduction modulo 2^p - 1 without general division
        s = (sq & m) + (sq >> p)
        if s >= m:
            s -= m
        s -= 2
        if s < 0:
            s += m
    return s == 0


def hunt_mersenne_primes(max_p: int = 4423, tf_k_limit: int = 2000) -> dict[str, object]:
    """Run a mini-GIMPS pipeline: prime sieve -> trial factoring -> Lucas-Lehmer."""
    t0 = time.perf_counter()
    exponents = sieve_simple(max_p)
    tf_eliminated = 0
    ll_tested = 0
    found: list[int] = []

    for p in exponents:
        if p == 2:
            found.append(2)
            continue
        if mersenne_trial_factor(p, k_limit=tf_k_limit) is not None:
            tf_eliminated += 1
            continue
        ll_tested += 1
        if lucas_lehmer(p):
            found.append(p)

    elapsed = time.perf_counter() - t0
    return {
        "max_p": max_p,
        "prime_exponents": len(exponents),
        "tf_eliminated": tf_eliminated,
        "ll_tested": ll_tested,
        "mersenne_exponents": found,
        "elapsed_s": elapsed,
    }


# ---------------------------------------------------------------------------
# §29: Cryptographic & Safe Prime Generator
# ---------------------------------------------------------------------------

def generate_prime(bits: int, rounds: int = 40) -> tuple[int, int]:
    """Generate a cryptographically random prime of exact bit length `bits`.

    Returns (prime, candidates_tested).
    """
    if bits < 16:
        raise ValueError("bits must be >= 16")
    candidates = 0
    high_bit = 1 << (bits - 1)
    while True:
        candidates += 1
        # Force top bit (exact bit length) and bottom bit (odd)
        n = secrets.randbits(bits) | high_bit | 1
        if any(n % sp == 0 for sp in SMALL_PRIMES if n != sp):
            continue
        if is_probable_prime(n, rounds=rounds):
            return n, candidates


def generate_safe_prime(bits: int, rounds: int = 40) -> tuple[int, int, int]:
    """Generate a safe prime p = 2*q + 1 where both p and q are prime.

    Uses the fast congruential filter: for q > 3 to have p = 2q + 1 prime,
    we must have q ≡ 2 (mod 3) so that p ≡ 2 (mod 3), hence q ≡ 5 (mod 6)
    and p ≡ 11 (mod 12).

    Returns (p, q, candidates_tested).
    """
    if bits < 16:
        raise ValueError("bits must be >= 16")
    q_bits = bits - 1
    high_bit = 1 << (q_bits - 1)
    candidates = 0
    while True:
        candidates += 1
        q = secrets.randbits(q_bits) | high_bit | 1
        if q % 3 != 2:
            continue
        p = (q << 1) + 1
        # Filter both q and p against small primes before Miller-Rabin
        if any(q % sp == 0 or p % sp == 0 for sp in SMALL_PRIMES if sp > 3):
            continue
        # Quick 1-round Fermat/MR screen on q before full test on both
        if not is_probable_prime(q, rounds=1):
            continue
        if not is_probable_prime(p, rounds=rounds):
            continue
        if is_probable_prime(q, rounds=rounds):
            return p, q, candidates


# ---------------------------------------------------------------------------
# §30: Verification Harness & Guide Fact Checker
# ---------------------------------------------------------------------------

def trial_division_naive(n: int) -> bool:
    """Textbook O(sqrt(n)) trial division for benchmarking and sanity checks."""
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def logarithmic_integral(x: float, steps: int = 2000) -> float:
    """Compute li(x) accurately via u = ln(t) substitution and Simpson's rule."""
    li_2 = 1.0451637801174927
    if x <= 2.0:
        return li_2
    a, b = math.log(2.0), math.log(float(x))
    n = steps if steps % 2 == 0 else steps + 1
    h = (b - a) / n
    f = lambda u: math.exp(u) / u
    total = f(a) + f(b)
    for i in range(1, n):
        u = a + i * h
        total += (4.0 if i % 2 == 1 else 2.0) * f(u)
    return li_2 + total * h / 3.0


def run_verification() -> None:
    print("=== PrimeHunter Verification & Benchmark Suite ===\n")

    # 1. Verify Prime Counting Function pi(x) vs x/ln(x) vs li(x)
    print("1. Prime Counting Function pi(x) vs PNT approximations:")
    expected_pi = {
        10: 4,
        100: 25,
        1_000: 168,
        10_000: 1_229,
        100_000: 9_592,
        1_000_000: 78_498,
        10_000_000: 664_579,
    }
    for x, exp in expected_pi.items():
        got = count_primes_segmented(x)
        assert got == exp, f"pi({x}) mismatch: {got} != {exp}"
        x_ln = x / math.log(x)
        li_x = logarithmic_integral(x)
        print(
            f"   x = 10^{int(math.log10(x))}: pi(x) = {got:>8,} | "
            f"x/ln(x) = {x_ln:>10,.1f} | li(x) = {li_x:>10,.1f} | "
            f"li(x)-pi(x) = {li_x - got:>+8,.1f}"
        )

    # 2. Verify Euclid primorial + 1 counterexample
    primorial_6 = 2 * 3 * 5 * 7 * 11 * 13
    assert primorial_6 + 1 == 30031 == 59 * 509
    assert is_prime_64(59) and is_prime_64(509)
    print(f"\n2. Euclid P_6 + 1 = {primorial_6 + 1} = 59 * 509 (composite!)")

    # 3. Verify Euler's polynomial n^2 + n + 41
    euler_primes = [n for n in range(40) if is_prime_64(n * n + n + 41)]
    assert len(euler_primes) == 40
    assert 40 * 40 + 40 + 41 == 1681 == 41 * 41
    print("3. Euler's n^2 + n + 41: prime for n=0..39; n=40 gives 1681 = 41^2.")

    # 4. Verify Carmichael numbers
    carmichaels = [
        (561, (3, 11, 17)),
        (1105, (5, 13, 17)),
        (1729, (7, 13, 19)),
        (2465, (5, 17, 29)),
        (2821, (7, 13, 31)),
    ]
    for c, factors in carmichaels:
        prod = 1
        for f in factors:
            prod *= f
            assert is_prime_64(f)
            assert (c - 1) % (f - 1) == 0  # Korselt's criterion
        assert prod == c
        assert pow(2, c - 1, c) == 1  # fools base-2 Fermat test
        assert not is_prime_64(c)     # caught by deterministic Miller-Rabin
    print("4. Carmichael numbers verified (561, 1105, 1729, 2465, 2821): fool Fermat, caught by MR.")

    # 5. Verify Fermat numbers F_0..F_5
    for k in range(5):
        fk = (1 << (1 << k)) + 1
        assert is_prime_64(fk), f"F_{k} should be prime"
    f5 = (1 << 32) + 1
    assert f5 == 4294967297 == 641 * 6700417
    print(f"5. Fermat F_0..F_4 prime; F_5 = {f5} = 641 * 6700417.")

    # 6. Verify classic Mersenne factorizations & Cole's M_67
    assert (1 << 11) - 1 == 2047 == 23 * 89
    assert (1 << 23) - 1 == 8388607 == 47 * 178481
    assert (1 << 67) - 1 == 193707721 * 761838257287
    assert mersenne_trial_factor(11) == 23
    assert mersenne_trial_factor(23) == 47
    assert mersenne_trial_factor(37) == 223
    print("6. Mersenne composite factors verified: M_11 (23), M_23 (47), M_37 (223), M_67 (Cole 1903).")

    # 7. Verify record prime decimal digit counts (Dec 2026)
    d_m52 = int(136279841 * math.log10(2)) + 1
    d_m51 = int(82589933 * math.log10(2)) + 1
    d_gfn = int(2097152 * math.log10(2524190)) + 1
    d_twin = int(math.log10(2996863034895) + 1290000 * math.log10(2)) + 1
    assert d_m52 == 41_024_320
    assert d_m51 == 24_862_048
    assert d_gfn == 13_426_224
    assert d_twin == 388_342
    print(
        f"7. Record digit counts verified: M_136279841 ({d_m52:,}), "
        f"M_82589933 ({d_m51:,}), GFN ({d_gfn:,}), Twin ({d_twin:,})."
    )

    # 8. Cross-check is_prime_64 against sieve_simple up to 100,000
    sieve_set = set(sieve_simple(100_000))
    mr_set = {n for n in range(100_001) if is_prime_64(n)}
    assert sieve_set == mr_set
    # Also check deterministic MR on large 64-bit primes & composites
    assert is_prime_64((1 << 61) - 1)  # M_61
    assert not is_prime_64(341550071728321)  # famous 7-prime-base strong pseudoprime (10670053 * 32010157)
    print("8. Deterministic 64-bit Miller-Rabin verified against sieve(100,000) and strong pseudoprime 341550071728321.")

    # 9. Run the Part 5 Mersenne Hunter up to M_4423
    print("\n9. Running PrimeHunter Mersenne pipeline up to p = 4423...")
    res = hunt_mersenne_primes(max_p=4423, tf_k_limit=2000)
    expected_m = [
        2, 3, 5, 7, 13, 17, 19, 31, 61, 89, 107, 127,
        521, 607, 1279, 2203, 2281, 3217, 4253, 4423,
    ]
    assert res["mersenne_exponents"] == expected_m, res["mersenne_exponents"]
    print(
        f"   Prime exponents <= 4423: {res['prime_exponents']} | "
        f"Trial-factor eliminated: {res['tf_eliminated']} | "
        f"Lucas-Lehmer tested: {res['ll_tested']} | "
        f"Found: {len(expected_m)} Mersenne primes in {res['elapsed_s']:.2f}s"
    )
    print(f"   Exponents: {res['mersenne_exponents']}")

    # 10. Generate a 256-bit cryptographic prime & 256-bit safe prime
    t0 = time.perf_counter()
    p256, c256 = generate_prime(256)
    dt256 = (time.perf_counter() - t0) * 1000
    assert p256.bit_length() == 256 and is_probable_prime(p256)

    t0 = time.perf_counter()
    sp256, sq255, sc256 = generate_safe_prime(256)
    dts256 = (time.perf_counter() - t0) * 1000
    assert sp256.bit_length() == 256 and sp256 == 2 * sq255 + 1
    assert is_probable_prime(sp256) and is_probable_prime(sq255)
    print(
        f"\n10. Crypto primes: 256-bit prime in {dt256:.1f} ms ({c256} candidates); "
        f"256-bit safe prime in {dts256:.1f} ms ({sc256} candidates)."
    )

    # 11. Benchmark comparison (§30)
    print("\n11. Benchmark summary:")
    t0 = time.perf_counter()
    td_count = sum(1 for n in range(2, 100_001) if trial_division_naive(n))
    t_td = time.perf_counter() - t0
    assert td_count == 9592

    t0 = time.perf_counter()
    s1_count = len(sieve_simple(1_000_000))
    t_s1 = time.perf_counter() - t0
    assert s1_count == 78498

    t0 = time.perf_counter()
    s2_count = count_primes_segmented(10_000_000)
    t_s2 = time.perf_counter() - t0
    assert s2_count == 664579

    t0 = time.perf_counter()
    mr_count = sum(1 for n in range(2, 100_001) if is_prime_64(n))
    t_mr = time.perf_counter() - t0
    assert mr_count == 9592

    print(f"   Naive trial division (to 10^5):  {t_td*1000:7.1f} ms")
    print(f"   Deterministic MR     (to 10^5):  {t_mr*1000:7.1f} ms")
    print(f"   Simple odd sieve     (to 10^6):  {t_s1*1000:7.1f} ms")
    print(f"   Segmented L1 sieve   (to 10^7):  {t_s2*1000:7.1f} ms")
    print("\nAll assertions passed.")


if __name__ == "__main__":
    run_verification()
