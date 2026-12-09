# The "Pro Enough" Guide to Prime Numbers: From Euclid to the Hunt for Giant Primes

**By Sam Posten, ProEnough LLC** · [proenough.com](https://proenough.com) · Edition 1.0 (December 2026) · Free under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

Prime numbers look deceptively simple on day one of school: a whole number bigger than 1 that you can only divide evenly by 1 and itself. Five minutes later, those same "simple" numbers are guarding every HTTPS connection on Earth, sitting at the heart of a \$1 million mathematics prize, and keeping thousands of volunteer GPUs busy around the globe searching for a single integer with over 41 million decimal digits. This guide is for students, programmers, and curious engineers who want to understand prime numbers deeply—without having to wade through a 600-page graduate monograph on analytic number theory first.

Assume you remember high-school algebra, basic exponents, and how to run a Python 3 script in a terminal. Assume nothing else. Whenever a new idea shows up, we start with intuition and a plain-English picture, write down the exact math without hand-waving, work a concrete example step by step, and then verify it with real Python code you can run on your own machine.

Being **"pro enough"** at prime numbers does not mean memorizing every theorem in Hardy and Wright or proving the Riemann Hypothesis before breakfast. It means you can read prime notation without flinching, write a cache-friendly sieve or a rock-solid 64-bit Miller-Rabin test without falling into the Carmichael number trap, explain exactly how mathematicians prove a 41-million-digit Mersenne number is prime using Fast Fourier Transforms and Gerbicz error checks, generate safe cryptographic primes without shooting yourself in the foot, and recognize immediately when a prime algorithm is lying or running ten thousand times slower than it should.

The guide is structured in six parts plus four appendices. Parts 1 and 2 build the foundations: why primes are the atoms of arithmetic, how sieves find them at L1-cache speed, and how the Prime Number Theorem predicts their density. Part 3 takes you through modern primality testing from Fermat's Little Theorem to Miller-Rabin, Baillie-PSW, primality certificates, and AKS. Part 4 pulls back the curtain on the modern hunt for giant primes—Mersenne numbers, Lucas-Lehmer, Irrational Base Discrete Weighted Transforms, GIMPS, and PrimeGrid. In Part 5, we tie everything together in a running hands-on Python project called **PrimeHunter** (`code/prime_hunter.py`), building a segmented sieve, a Mersenne trial-factor pre-screener, a deterministic 64-bit Miller-Rabin engine, a Lucas-Lehmer hunter that finds all 20 Mersenne primes up to $M_{4423}$ in under three seconds, and a safe cryptographic prime generator. Part 6 covers real-world cryptography, factoring, the greatest unsolved mysteries of prime theory, and a symptom-to-action troubleshooting playbook.

*Last updated: December 2026. Record prime sizes, GIMPS double-checking ranks, EFF prize status, and formal verification progress on open problems move over time—check `mersenne.org` and `t5k.org` for the latest verified records.*

---

## Part 1: The Atoms of Arithmetic

### 1. Why Prime Numbers Matter (A 90-Second History)

Strip every positive whole number down to its smallest multiplicative pieces, and you always hit the same indivisible bedrock: the prime numbers $2, 3, 5, 7, 11, 13, 17, 19, \dots$. Chemists have the periodic table; mathematicians have the primes. Every composite integer is a molecule built out of primes multiplied together in one—and only one—way.

Humans have noticed primes for longer than we have had paper. The **Ishango bone**, a 20,000-year-old carved fibula from Central Africa, carries a column reading 11, 13, 17, and 19—intriguing, though historians debate whether it records primes or lunar counts. The first unmistakable milestone came around 300 BCE in Alexandria, when **Euclid** proved in *Elements* that there are infinitely many primes and that factorizations are unique. A century later, **Eratosthenes** invented the sieve that still beats naive division on modern CPUs.

For centuries, primes were pure intellectual sport. **Pierre de Fermat** (1640s) discovered a modular fingerprint shared by every prime, and **Marin Mersenne** (1644) published a famous list of primes of the form $2^p - 1$. In the 1700s, **Leonhard Euler** linked primes to calculus via the zeta function. In 1792, fifteen-year-old **Carl Friedrich Gauss** conjectured that prime density thins out like $1/\ln x$; in 1859, **Bernhard Riemann** wrote an eight-page paper connecting the exact error in Gauss's guess to complex zeros—launching the most famous open problem in mathematics.

In 1940, G. H. Hardy famously boasted that number theory had no commercial or military use. Thirty-seven years later, Rivest, Shamir, and Adleman published **RSA**, exploiting the gap between multiplying two 300-digit primes (microseconds) and factoring their product back apart (billions of years). Overnight, primes became the backbone of HTTPS, SSH, code signing, and banking.

Meanwhile, hunting giant primes became an extreme stress test for silicon. Raphael Robinson's 1952 SWAC mainframe gave way to Cray supercomputers (1979–1994), and in 1996 George Woltman launched **GIMPS** (Great Internet Mersenne Prime Search), letting home PCs dominate the record books for 28 straight years. On October 12, 2024, former NVIDIA engineer **Luke Durant** broke that CPU streak using cloud GPUs across 17 countries to discover $M_{136279841} = 2^{136,279,841} - 1$—a **41,024,320-digit** giant. Learning primes teaches algorithms, modular arithmetic, CPU caching, probability, and cryptographic engineering in one sweep.

> [!NOTE]
> **Why study primes as an engineer?** Hash tables, SSH keys, Fast Fourier Transforms, and error-checked distributed workloads all stand directly on prime-number engineering.

---

### 2. What Is (and Isn't) a Prime Number

Let's get the definition completely airtight, because one small edge case trips up students and production code alike.

> **Definition:** A **prime number** is an integer $p > 1$ whose only positive divisors are $1$ and $p$. An integer $n > 1$ that is not prime is called **composite**—meaning it can be written as $n = a \cdot b$ with integers $1 < a, b < n$.

Check the first few integers against this definition:

| Integer $n$ | Positive Divisors | Classification | Why |
|---|---|---|---|
| $0$ | Every positive integer | Neither | $0 = 0 \cdot k$ for all $k$; infinitely many divisors |
| $1$ | $\{1\}$ | Unit (neither) | Only one positive divisor; excluded so factorization stays unique |
| $2$ | $\{1, 2\}$ | **Prime** | The smallest prime and the **only even prime** |
| $3$ | $\{1, 3\}$ | **Prime** | Odd, divisible only by $1$ and $3$ |
| $4$ | $\{1, 2, 4\}$ | Composite | $4 = 2 \times 2$ |
| $5$ | $\{1, 5\}$ | **Prime** | Divisible only by $1$ and $5$ |
| $6$ | $\{1, 2, 3, 6\}$ | Composite | $6 = 2 \times 3$ |

Wait: why is **$1$ not prime**? Every textbook says "by definition," which feels like a cop-out until you see what breaks if you allow $1$ into the club. Suppose $1$ were prime. Then how do you write $12$ as a product of primes?

$$
12 = 2^2 \cdot 3 = 1 \cdot 2^2 \cdot 3 = 1^2 \cdot 2^2 \cdot 3 = 1^{99} \cdot 2^2 \cdot 3
$$

Every single number would suddenly have *infinitely many* different prime factorizations! The Fundamental Theorem of Arithmetic (§3) would collapse, and almost every theorem in number theory would have to open with the annoying disclaimer "for every prime $p \neq 1$." Instead, algebra gives $1$ its own accurate category: a **unit** (an integer that has a multiplicative inverse inside the integers, namely $1$ and $-1$). So the positive integers partition cleanly into three disjoint buckets:

- **The unit:** $1$
- **The primes:** $2, 3, 5, 7, 11, 13, \dots$
- **The composites:** $4, 6, 8, 9, 10, 12, \dots$

What about negative numbers like $-7$? In everyday arithmetic and programming, "prime" means *positive* prime ($p > 1$). In abstract ring theory, $-7$ is an *associate* of $7$ (a prime multiplied by the unit $-1$), which is why functions like `is_prime(-7)` in math libraries return `False`.

And spare a moment of appreciation for **$2$**, the oddest prime of all—because it is even. Every even integer $2k$ with $k > 1$ is divisible by $2$ and therefore composite, leaving $2$ as the sole even prime. Because of $2$, almost every fast prime algorithm special-cases $2$ on line one and then steps by $2$ through odd numbers only, cutting memory and work in half immediately.

> **Try It Yourself (3 mins):** Without writing code, classify each integer in $\{-5, 0, 1, 2, 51, 57, 91, 97\}$ as prime, composite, or neither. Watch out for "fake primes" like $51$, $57$, and $91$—each one looks prime at a glance! Check your answers in Python by searching for divisors up to $\sqrt{n}$.

---

### 3. The Fundamental Theorem of Arithmetic

Take the number $360$ and break it into factors however you feel like. Your friend starts with $360 = 36 \times 10$, splits $36 = 6 \times 6 = 2 \cdot 3 \cdot 2 \cdot 3$, and splits $10 = 2 \cdot 5$. You start with $360 = 9 \times 40$, split $9 = 3 \cdot 3$, and split $40 = 8 \cdot 5 = 2 \cdot 2 \cdot 2 \cdot 5$. Sort both piles from smallest to largest, and you both end up with the exact same multiset of primes:

$$
360 = 2^3 \cdot 3^2 \cdot 5
$$

```mermaid
flowchart TD
    A["360"] --> B["36 x 10"]
    A --> C["9 x 40"]
    B --> D["(2 x 3) x (2 x 3) x (2 x 5)"]
    C --> E["(3 x 3) x (2 x 2 x 2 x 5)"]
    D --> F["Canonical Form: 2^3 x 3^2 x 5"]
    E --> F
```

It feels so obvious that you might wonder why it needs a grand title. Here is the formal statement:

> **Fundamental Theorem of Arithmetic (FTA):** Every integer $n > 1$ can be written as a product of prime numbers, $n = p_1^{e_1} p_2^{e_2} \cdots p_k^{e_k}$ (with $p_1 < p_2 < \cdots < p_k$ and $e_i \ge 1$), and this factorization is **unique** up to the order of the factors.

Is uniqueness actually automatic in math, or is it special? It is surprisingly special! Consider the "Hilbert numbers"—the set $H = \{1, 5, 9, 13, 17, 21, \dots\}$ of integers of the form $4k + 1$. Multiplying any two numbers in $H$ gives another number in $H$. Inside this miniature world, $9$, $21$, $49$, and $33$ cannot be factored using smaller elements of $H$ (since $3$ and $7$ are not in $H$), so they act like "primes" of $H$. Yet:

$$
441 = 9 \times 49 = 21 \times 21
$$

Two completely different "prime" factorizations of the same number! Why does ordinary integer arithmetic avoid this chaos? Because of **Euclid's Lemma**: if a prime $p$ divides a product $ab$, then $p$ must divide $a$ or $p$ must divide $b$ (or both). That lemma is proved using Bézout's identity ($\gcd(a, b) = ax + by$), which comes from the Euclidean division algorithm. Without Euclid's Lemma, unique factorization fails.

Once you have unique prime factorization, three everyday tools become effortless:

1. **Divisor count $d(n)$:** For $n = p_1^{e_1} \cdots p_k^{e_k}$, each prime $p_i$ has $e_i + 1$ exponent choices ($0\dots e_i$). Thus $360 = 2^3 \cdot 3^2 \cdot 5^1$ has $(3+1)(2+1)(1+1) = 24$ positive divisors.
2. **GCD and LCM:** Line up the prime exponents of $a$ and $b$: take the **minimum** of each exponent for $\gcd(a, b)$ and the **maximum** for $\operatorname{lcm}(a, b)$, immediately proving $\gcd(a, b) \cdot \operatorname{lcm}(a, b) = a \cdot b$.
3. **Irrationality of $\sqrt{2}$:** If $\sqrt{2} = a/b$, then $a^2 = 2b^2$. By FTA, $2$ appears an *even* number of times in $a^2$ and an *odd* number of times in $2b^2$—contradiction!

Here is a quick Python function that computes the prime factorization of any moderate integer and counts its divisors:

```python
def factorize(n: int) -> dict[int, int]:
    factors: dict[int, int] = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d = 3 if d == 2 else d + 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors

f = factorize(360)
print(f)  # {2: 3, 3: 2, 5: 1}
```

> **Try It Yourself (4 mins):** Factor $2520$ and $1000000$ by hand into prime powers, compute how many positive divisors each one has, and find $\gcd(360, 2520)$ and $\operatorname{lcm}(360, 2520)$ purely from their prime exponents. Verify with `factorize()` in Python.

---

### 4. Why There Are Infinitely Many Primes (Euclid and Euler)

Primes get scarcer as numbers get larger: there are 25 primes below 100, only 16 between 900 and 1,000, and fewer than 7 per 100 integers around one million. Could primes eventually dry up completely, leaving nothing but composites forever after some giant cutoff?

Around 300 BCE, Euclid proved the answer is **no** in one of the cleanest arguments ever recorded. Here is how it works:

> **Theorem (Euclid):** There are infinitely many prime numbers.
>
> **Proof:** Suppose someone hands you any finite list of primes $p_1, p_2, \dots, p_k$. Form the integer $N = (p_1 \cdot p_2 \cdots p_k) + 1$. Because $N > 1$, by the Fundamental Theorem of Arithmetic $N$ has at least one prime divisor $q$. Can $q$ be any of the primes $p_1, \dots, p_k$ already on our list? No—dividing $N$ by any $p_i$ leaves a remainder of $1$, never $0$. Therefore $q$ is a **new** prime not on our list. Since no finite list can ever contain all primes, there must be infinitely many primes. $\square$

Wait—stop right here and dodge the single most common misreading of Euclid's proof! Many people casually remember it as saying "multiply the first $k$ primes and add $1$, and you get a new prime." **That is false.** Euclid never claimed $N$ itself has to be prime—only that $N$ has a *prime factor* not on the list! Let's check the first six primorials plus one ($P_k + 1$):

- $2 + 1 = 3$ (prime)
- $2 \cdot 3 + 1 = 7$ (prime)
- $2 \cdot 3 \cdot 5 + 1 = 31$ (prime)
- $2 \cdot 3 \cdot 5 \cdot 7 + 1 = 211$ (prime)
- $2 \cdot 3 \cdot 5 \cdot 7 \cdot 11 + 1 = 2311$ (prime)
- $2 \cdot 3 \cdot 5 \cdot 7 \cdot 11 \cdot 13 + 1 = 30031 = 59 \times 509$ (**composite!**)

At $k = 6$, $N = 30031$ is composite, yet Euclid's proof works without a scratch: neither $59$ nor $509$ was in $\{2, 3, 5, 7, 11, 13\}$, so both are brand-new primes!

#### Euler's Analytic Proof (1737)

Leonhard Euler proved something even stronger: the sum of prime reciprocals diverges to infinity:

$$
\frac{1}{2} + \frac{1}{3} + \frac{1}{5} + \frac{1}{7} + \frac{1}{11} + \cdots = \infty.
$$

Multiply the geometric series for every prime $p$:

$$
\prod_{p\text{ prime}} \frac{1}{1 - p^{-1}} = \prod_{p} \left(1 + \frac{1}{p} + \frac{1}{p^2} + \cdots\right) = \sum_{n=1}^{\infty} \frac{1}{n} = \infty.
$$

By unique factorization (§3), expanding the product generates every fraction $1/n$ *exactly once*. If only finitely many primes existed, the left product would be finite—contradicting the divergent harmonic series on the right! Taking logs shows $\sum_{p \le x} 1/p \approx \ln(\ln x)$, proving primes are denser than perfect squares ($\sum 1/n^2 = \pi^2/6$).

> **Try It Yourself (4 mins):** Write a 5-line Python snippet to check $P_k + 1$ for $k = 1, 2, \dots, 10$ (where $P_k$ is the product of the first $k$ primes). Which values of $k$ produce a prime $P_k + 1$, and what is the smallest prime factor when $P_k + 1$ is composite?

---

### 5. Divisibility Rules, Trial Division & the Square-Root Ceiling

Suppose someone hands you an integer $n$—say $n = 221$ or $n = 10007$—and asks whether it is prime. The most direct idea in the world is **trial division**: test whether $2, 3, 4, \dots$ divide $n$ evenly. If none of them do, $n$ must be prime.

How high do you have to test? Do you need to check every number up to $n - 1$? Not even close!

> **The Square-Root Ceiling:** If $n > 1$ is composite, then $n$ has at least one prime divisor $p \le \sqrt{n}$.

**Why?** Suppose $n = a \cdot b$ with $1 < a \le b < n$. If $a$ were strictly larger than $\sqrt{n}$, then $b \ge a > \sqrt{n}$ as well, forcing $a \cdot b > \sqrt{n} \cdot \sqrt{n} = n$—a contradiction! So the smaller factor $a$ (and any prime divisor of $a$) must satisfy $p \le a \le \sqrt{n}$.

Look at what that single observation saves you:

- To test $n = 10{,}007$, you do not check 10,005 divisors—you stop at $\lfloor \sqrt{10007} \rfloor = 100$.
- Better yet, you only need to test **prime** divisors $\le 100$ (just 25 numbers!), or if you don't have a prime list handy, test $2$, $3$, and then numbers of the form $6k \pm 1$.

Why $6k \pm 1$? Every integer falls into one of six remainders modulo $6$:

- $6k, 6k+2, 6k+4$ are all divisible by $2$.
- $6k+3$ is divisible by $3$.
- That leaves **only** $6k + 1$ and $6k + 5$ (equivalently $6k \pm 1$) for every prime $p > 3$!

Testing $6k \pm 1$ eliminates $2/3$ of all trial divisors with almost zero extra code. Notice, however, that $6k \pm 1$ is a *necessary* condition, not a *sufficient* one: $25 = 6(4) + 1$ and $35 = 6(6) - 1$ are composite.

#### Everyday Divisibility Tricks (and Why They Work)

Before touching a computer, mental divisibility rules can kill small factors instantly:

| Divisor | Quick Test in Base 10 | Why It Works (Modular Arithmetic) |
|---|---|---|
| $2$ | Last digit is $0, 2, 4, 6, 8$ | $10 \equiv 0 \pmod 2$ |
| $3$ | Sum of digits is divisible by $3$ | $10 \equiv 1 \pmod 3$, so $10^k \equiv 1 \pmod 3$ |
| $5$ | Last digit is $0$ or $5$ | $10 \equiv 0 \pmod 5$ |
| $9$ | Sum of digits is divisible by $9$ | $10 \equiv 1 \pmod 9$ |
| $11$ | Alternating sum of digits is divisible by $11$ | $10 \equiv -1 \pmod{11}$, so $10^k \equiv (-1)^k$ |

Let's work an example by hand: is $n = 221$ prime? $\sqrt{221} \approx 14.87$, so we only check primes $\le 14$: $\{2, 3, 5, 7, 11, 13\}$.

- Not even (not $2$). Digit sum $2+2+1=5$ (not $3$). Ends in $1$ (not $5$).
- $221 = 7 \times 31 + 4$ (not $7$). Alternating sum $2 - 2 + 1 = 1$ (not $11$).
- $221 = 13 \times 17 + 0$ — **hit!** $221 = 13 \times 17$ is composite.

Here is a clean $6k \pm 1$ trial-division function in Python:

```python
import math

def is_prime_trial(n: int) -> bool:
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    limit = math.isqrt(n)
    d = 5
    while d <= limit:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True
```

Notice we used `math.isqrt(n)` rather than `int(n ** 0.5)`. IEEE-754 64-bit floats only carry 53 bits of precision, so `int(n ** 0.5)` returns wrong square roots above $2^{53} \approx 9 \times 10^{15}$, whereas `math.isqrt(n)` stays exact at any size.

Trial division runs in $O(\sqrt{n})$ worst-case time: milliseconds at 12 digits ($\sqrt{n} \approx 10^6$), billions of seconds at 30 digits ($\sqrt{n} = 10^{15}$), and utterly impossible for 300-digit RSA primes ($\sqrt{n} = 10^{150}$). That wall motivates sieves (Part 2) and modular primality tests (Part 3).

> **Try It Yourself (4 mins):** Test $n = 299$ and $n = 317$ by hand using only prime trial divisors $\le \sqrt{n}$. Then time `is_prime_trial(1_000_000_007)` vs. `is_prime_trial(10**13 + 37)` in Python to feel the $O(\sqrt{n})$ wall firsthand.

---

### 6. Setting Up Your Python 3 Prime Lab

Every single algorithm in this guide—including the entire **PrimeHunter** project in Part 5—runs in **pure Python 3 standard library** with zero mandatory third-party installs. Why Python 3? Three reasons make it an extraordinary prime-number lab:

1. **Arbitrary-precision integers out of the box:** In C, Rust, or JavaScript (`Number`), integers overflow at 64 bits (or 53 bits). In Python, computing `2 ** 1279 - 1` (a 386-digit Mersenne prime) or `2 ** 4423 - 1` (1,332 digits) works natively with exact arithmetic and Karatsuba multiplication under the hood.
2. **Built-in fast modular exponentiation:** `pow(base, exp, mod)` runs in C using binary exponentiation (square-and-multiply), evaluating $3^{10^{100}} \bmod n$ in microseconds without ever forming the astronomical intermediate power.
3. **Cryptographic randomness & exact math in stdlib:** `secrets.randbits()` pulls directly from the OS cryptographically secure RNG (CSPRNG), `math.isqrt()` gives exact integer square roots, and `math.gcd()` runs fast C-level Euclidean GCD.

Check your Python version in a terminal (see *The "Pro Enough" New User's Guide to Linux* if you want a quick terminal refresher):

```bash
python3 --version
```

Any Python **3.10+** works great (Python 3.12–3.14 ships with even faster integer arithmetic and `int.bit_count()`). Let's run a 30-second smoke test in an interactive session or one-liner:

```python
import math, secrets

# 1. Exact bit-length and decimal digit count of M_136279841
p = 136_279_841
digits = int(p * math.log10(2)) + 1
print(f"M_{p} has {digits:,} decimal digits")
# Output: M_136279841 has 41,024,320 decimal digits

# 2. Fast modular exponentiation: 2^11 mod 23
print("2^11 mod 23 =", pow(2, 11, 23))  # 1 (meaning 23 divides 2^11 - 1 = 2047!)

# 3. Exact integer square root on a 100-digit number
big = 10**100 + 1
print("isqrt bit length:", math.isqrt(big).bit_length())  # 167
```

One Python 3.11+ quirk to know right away: converting an integer with more than **4,300 decimal digits** directly to a base-10 string via `str(n)` or `print(n)` raises `ValueError: Exceeds the limit (4300 digits) for integer string conversion`. That safeguard protects web servers from quadratic-time decimal conversion DoS attacks. When you intentionally want to print a huge prime (say $M_{19937}$, which has 6,002 digits), either compute its digit count via `int(p * math.log10(2)) + 1` or lift the limit locally with `sys.set_int_max_str_digits(0)`.

> [!TIP]
> **Optional power tools:** Everything in this guide needs only standard Python 3. If you later want C-speed big integers and built-in number theory in Python, install **SymPy** (`sympy.isprime`, `sympy.factorint`) or **gmpy2** (Python bindings to the GNU Multiple Precision library, GMP), or explore **PARI/GP** for interactive number theory. For quick sanity checks in a browser, **Wolfram Alpha** and the **OEIS** (`oeis.org`) are free and indispensable.

> **Try It Yourself (3 mins):** Open `python3` and verify the decimal digit counts of the two largest known Mersenne primes ($M_{82589933}$ and $M_{136279841}$) and the largest known non-Mersenne prime ($2524190^{2097152} + 1$) using `math.log10()`. Remember that for $a^b + 1$ with $a \ge 2$, the digit count is $\lfloor b \log_{10}(a) \rfloor + 1$.

---

## Part 2: Sieves, Patterns & Prime Distribution

### 7. The Sieve of Eratosthenes

Testing one number at a time with trial division is fine when you have one number to check. What if you want *every* prime up to 10,000,000? Running trial division ten million times wastes enormous effort repeatedly dividing every integer by $2, 3, 5, 7, \dots$.

Around 240 BCE, Eratosthenes flipped the question upside down: **instead of dividing to find composites, multiply to cross them out.**

Start with a table of integers from $2$ to $N$, all unmarked:

1. Find the smallest unmarked number $p$ (initially $p = 2$). It must be prime.
2. Mark every multiple of $p$ starting at $p^2$ ($p^2, p^2 + p, p^2 + 2p, \dots \le N$) as composite.
3. Repeat until $p^2 > N$. Every number still unmarked is prime!

Wait: **why can we start marking at $p^2$ instead of $2p$?** Think about any smaller multiple $k \cdot p$ where $k < p$. Because $k < p$, $k$ has a prime factor $q \le k < p$, which means $k \cdot p$ was *already* crossed out during an earlier pass for $q$! Starting at $p^2$ skips redundant writes, and stopping once $p > \sqrt{N}$ guarantees zero wasted passes.

![Sieve of Eratosthenes from 1 to 100 showing four passes for primes 2, 3, 5, and 7 leaving 25 primes unmarked](figures/fig01_sieve_eratosthenes.svg)

*Figure 1. The Sieve of Eratosthenes up to 100. Four passes (multiples of 2, 3, 5, and 7) cross out all 74 composites; pass 4 only touches three previously unmarked cells (49, 77, and 91).*

How fast is this? For each prime $p \le \sqrt{N}$, we perform roughly $N / p$ array writes. Summing across all primes up to $\sqrt{N}$ uses Mertens's second theorem ($\sum_{p \le x} \frac{1}{p} \approx \ln \ln x$):

$$
\text{Total writes} \approx N \sum_{p \le \sqrt{N}} \frac{1}{p} = O(N \log \log N).
$$

Look how absurdly close $O(N \log \log N)$ is to linear $O(N)$! Even at $N = 10^9$, $\ln(\ln(10^9)) \approx 3.03$. In other words, the Sieve of Eratosthenes touches each number an average of only **three times**—no divisions, no remainders, just sequential memory strides!

In Python, slice assignment on a `bytearray` pushes the entire inner crossing-out loop into compiled C (`memset`-like speed), making it 20–50x faster than a Python `for` loop:

```python
import math

def sieve_odd(limit: int) -> list[int]:
    if limit < 2:
        return []
    # Index i stores odd number 2*i + 1
    size = (limit // 2) + 1
    flags = bytearray(b"\x01") * size
    flags[0] = 0  # 1 is not prime
    for p in range(3, math.isqrt(limit) + 1, 2):
        if flags[p >> 1]:
            start = (p * p) >> 1
            flags[start::p] = bytearray(len(flags[start::p]))
    return [2] + [2 * i + 1 for i in range(1, size) if flags[i] and 2 * i + 1 <= limit]
```

Storing only odd numbers immediately halves both RAM and writes. On a typical laptop, `sieve_odd(1_000_000)` finds all **78,498 primes** under one million in about **14 milliseconds**!

> **Try It Yourself (4 mins):** Trace the Sieve of Eratosthenes by hand on $1\dots 50$ and list the exact numbers newly crossed out during the $p = 5$ pass (not already crossed out by $2$ or $3$). Then run `sieve_odd(1_000_000)` in Python and check the 10,000th prime (zero-indexed `primes[9999]`).

---

### 8. Wheel Factorization & the Cache-Friendly Segmented Sieve

The odd-only sieve from §7 is already lightning fast up to a few million—so what happens when you try to sieve up to $N = 10^9$ (one billion)?

Two walls slam into you at once:

1. **RAM wall:** A `bytearray` for odd numbers up to $10^9$ takes 500 MB. Up to $10^{10}$ it takes 5 GB.
2. **CPU cache wall:** Modern CPUs have a tiny, blazingly fast **L1 data cache** (typically 32–128 KB per core) and a medium **L2 cache** (256 KB–4 MB). When your sieve array is 500 MB, every stride of `p` misses L1, misses L2, misses L3, and stalls waiting on main RAM—making each write 50–100x slower!

The cure is the **Segmented Sieve**, paired optionally with **Wheel Factorization**.

#### Idea 1: Segmented Sieve (Fit Inside CPU Cache!)

Notice that to sieve up to $N = 10^9$, you only ever need base primes up to $\sqrt{10^9} \approx 31{,}622$. There are only **3,401** such primes—they fit in 14 KB of memory! Instead of allocating one gigantic 500 MB array for $[3, N]$, we slice $[3, N]$ into fixed-size **segments** (for example, 32,768 odd numbers = 32 KB, fitting completely inside L1 cache):

```mermaid
flowchart LR
    A["Base Sieve up to sqrt(N)"] --> B["Base Primes List (tiny)"]
    B --> C["Segment 1: 3..65537 (32 KB in L1)"]
    B --> D["Segment 2: 65539..131073 (32 KB in L1)"]
    B --> E["Segment k: ... up to N"]
    C --> F["Emit / Count Primes"]
    D --> F
    E --> F
```

For each segment `[low, high]`:

1. Allocate (or reuse) a fresh 32 KB `bytearray` initialized to `1`.
2. For each odd base prime $p \le \sqrt{\text{high}}$, find the first odd multiple of $p$ that is $\ge \max(p^2, \text{low})$ and stride through only that 32 KB window.
3. Count or yield the surviving primes, then immediately discard the segment and move to the next window.

Memory drops from $O(N)$ to $O(\sqrt{N} + \Delta)$ where $\Delta$ is the segment size, and every write stays hot inside L1/L2 cache! In our verified benchmark (`code/prime_hunter.py`), counting all **664,579** primes up to $10{,}000{,}000$ with a 32 KB segmented sieve takes **36.4 milliseconds** in pure Python while using less than 64 KB of working memory.

#### Idea 2: Wheel Factorization

Skipping multiples of $2$ (a mod-2 wheel) cuts candidates to $50\%$. Skipping multiples of $2, 3,$ and $5$ ($2 \cdot 3 \cdot 5 = 30$) gives a **mod-30 wheel**, where only **8** of every 30 integers are coprime to 30:

$$
r \in \{1, 7, 11, 13, 17, 19, 23, 29\} \pmod{30}.
$$

Every prime $> 5$ lands on one of those 8 spokes—cutting out $73.3\%$ of integers upfront and packing 30 integers neatly into **1 byte (8 bits)**! A **mod-210 wheel** ($2\cdot 3\cdot 5\cdot 7$) leaves 48 spokes ($22.9\%$), after which table overhead flattens gains. In pure Python, an odd-only segmented sieve wins because `bytearray` slice writes run at C speed; in C/C++/Rust tools like `primesieve`, mod-30 and mod-210 wheels shine.

> **Try It Yourself (5 mins):** In a mod-30 wheel, check which spoke $n \bmod 30$ each prime between $31$ and $70$ lands on. Then compute what fraction of integers survive a mod-210 wheel ($2 \cdot 3 \cdot 5 \cdot 7$): recall Euler's totient $\varphi(210) = (2-1)(3-1)(5-1)(7-1)$.

---

### 9. The Prime Counting Function & the Prime Number Theorem

Now zoom out from individual primes to the macro view. Define the **prime counting function** $\pi(x)$ as the number of primes less than or equal to $x$ (this $\pi$ has nothing to do with $3.14159\dots$—mathematicians simply ran out of letters!).

For example, $\pi(10) = 4$ (counting $2, 3, 5, 7$) and $\pi(100) = 25$. Looking closely at a list of primes, they seem erratic and unpredictable. Yet when you step back and graph $\pi(x)$ up to millions or billions, the jagged staircase flattens into one of the smoothest curves in mathematics.

In 1792, fifteen-year-old Gauss studied prime tables in blocks of 1,000 and noticed that the probability a randomly chosen integer near $x$ is prime is roughly $1 / \ln(x)$. Integrating that local density from $2$ to $x$ gave Gauss the **logarithmic integral**, $\operatorname{li}(x)$:

$$
\operatorname{li}(x) = \int_0^x \frac{dt}{\ln t} \approx \operatorname{li}(2) + \int_2^x \frac{dt}{\ln t}, \quad \operatorname{li}(2) \approx 1.04516.
$$

(Some authors write $\operatorname{Li}(x) = \int_2^x \frac{dt}{\ln t}$, which differs from $\operatorname{li}(x)$ by just $1.045$.) A simpler, cruder cousin is $x / \ln(x)$. Over a century after Gauss's guess, in 1896, Jacques Hadamard and Charles Jean de la Vallée Poussin independently proved the **Prime Number Theorem (PNT)** using complex analysis:

$$
\lim_{x \to \infty} \frac{\pi(x)}{x / \ln x} = 1 \quad \text{and} \quad \lim_{x \to \infty} \frac{\pi(x)}{\operatorname{li}(x)} = 1.
$$

In plain English: the relative error of both $x/\ln x$ and $\operatorname{li}(x)$ shrinks to $0\%$ as $x \to \infty$. Let's compare both formulas against our verified exact counts from `code/prime_hunter.py`:

| $x$ | Exact $\pi(x)$ | $x / \ln x$ | Error $(x/\ln x - \pi)$ | $\operatorname{li}(x)$ | Error $(\operatorname{li} - \pi)$ |
|---:|---:|---:|---:|---:|---:|
| $10^1$ | $4$ | $4.3$ | $+0.3$ | $6.2$ | $+2.2$ |
| $10^2$ | $25$ | $21.7$ | $-3.3$ | $30.1$ | $+5.1$ |
| $10^3$ | $168$ | $144.8$ | $-23.2$ | $177.6$ | $+9.6$ |
| $10^4$ | $1{,}229$ | $1{,}085.7$ | $-143.3$ | $1{,}246.1$ | $+17.1$ |
| $10^5$ | $9{,}592$ | $8{,}685.9$ | $-906.1$ | $9{,}629.8$ | $+37.8$ |
| $10^6$ | $78{,}498$ | $72{,}382.4$ | $-6{,}115.6$ | $78{,}627.5$ | $+129.5$ |
| $10^7$ | $664{,}579$ | $620{,}420.7$ | $-44{,}158.3$ | $664{,}918.4$ | $+339.4$ |

Look at that bottom row! At $x = 10^7$, $x / \ln x$ misses by **44,158 primes** ($6.6\%$ low), whereas $\operatorname{li}(x)$ misses by only **339 primes** ($0.05\%$ high)! Why is $\operatorname{li}(x)$ so dramatically better? Because integrating by parts gives the asymptotic expansion:

$$
\operatorname{li}(x) = \frac{x}{\ln x} + \frac{x}{(\ln x)^2} + \frac{2x}{(\ln x)^3} + \cdots
$$

$x / \ln x$ throws away the huge second term $x / (\ln x)^2$, while $\operatorname{li}(x)$ keeps every correction term automatically.

![Prime Number Theorem comparison showing exact pi(x) versus li(x) and x/ln(x) counts and ratios up to 10^7](figures/fig02_pnt_pi_vs_li.svg)

*Figure 2. Left: $\pi(x)$, $\operatorname{li}(x)$, and $x/\ln x$ up to $x = 2{,}000$. Right: ratios to exact $\pi(x)$ from $10^2$ to $10^7$, showing $\operatorname{li}(x)$ converging rapidly to $1.000$ while $x/\ln x$ trails far below.*

#### Two Engineer's Rules of Thumb from PNT

1. **Random $b$-bit primes:** Near $2^b$, prime density is $\approx 1 / (b \ln 2) \approx 1.44 / b$. Around 1,024 bits ($1024 \ln 2 \approx 710$), roughly **1 in 355 odd integers** is prime.
2. **Size of the $n$-th prime:** $p_n \approx n(\ln n + \ln \ln n - 1)$. At $n = 10^6$, this predicts $15{,}441{,}000$ vs. exact $15{,}485{,}863$.

Although $\operatorname{li}(x) > \pi(x)$ across our entire table, J. E. Littlewood proved in 1914 that $\pi(x) - \operatorname{li}(x)$ **changes sign infinitely often**, with the first crossover guaranteed below **Skewes's bound** ($\approx 1.397 \times 10^{316}$).

> **Try It Yourself (4 mins):** Using PNT, estimate how many 256-bit odd integers you expect to test on average before finding a 256-bit prime (note $\ln(2^{256}) = 256 \ln 2 \approx 177.4$). Then estimate the 100,000th prime using $p_n \approx n(\ln n + \ln \ln n - 1)$ and compare with the exact value ($1{,}299{,}709$).

---

### 10. Prime Gaps, Chebyshev's Bias & the Ulam Spiral

The Prime Number Theorem tells us the *average* spacing between consecutive primes near $x$ is $\ln x$. Around $x = 1{,}000$, $\ln(1000) \approx 6.9$, so primes are roughly 7 apart on average. Around a 300-digit RSA prime ($x \approx 10^{300}$), $\ln x \approx 690$.

Locally, however, primes are wildly bumpy. Define the $n$-th **prime gap** as $g_n = p_{n+1} - p_n$. Sometimes consecutive primes sit as close as possible ($g_n = 2$, like $11$ and $13$, or $1{,}000{,}000{,}007$ and $1{,}000{,}000{,}009$). Other times, vast deserts appear with not a single prime in sight.

#### Proof That Prime Deserts Get Arbitrarily Wide

For any target length $L$, consider the $L$ consecutive integers:

$$
(L + 1)! + 2,\quad (L + 1)! + 3,\quad \dots,\quad (L + 1)! + (L + 1).
$$

Every term $(L+1)! + k$ ($2 \le k \le L+1$) is divisible by $k$, so all $L$ consecutive integers are composite! Prime deserts grow **arbitrarily wide** (in practice, huge gaps appear far earlier: the first gap $\ge 20$ occurs at $887 \to 907$, and the first $\ge 100$ near $370{,}261$).

#### Chebyshev's Bias (Prime Number Races)

Every prime $p > 2$ is either $4k + 1$ or $4k + 3$, and Dirichlet's Theorem guarantees a 50/50 split asymptotically. Yet in 1853, Pafnuty Chebyshev noticed that Team $4k + 3$ stays ahead over **99.59%** of the time (logarithmic density)—up to $1{,}000$, it leads 87 to 80, and Team $4k + 1$ never leads until $x = 26{,}861$. Why? Because every prime square $p^2$ satisfies $p^2 \equiv 1 \pmod 4$, exerting a persistent negative drag on the $4k + 1$ count.

#### The Ulam Spiral

In 1963, Stanislaw Ulam spiraled $1, 2, 3, \dots$ on grid paper during a conference talk and circled the primes—revealing striking **diagonal streaks** instead of random noise.

![Mathematically generated 41x41 Ulam spiral showing prime numbers clustering along quadratic diagonals](figures/fig03_ulam_spiral.svg)

*Figure 3. An exact $41 \times 41$ Ulam spiral (integers $1$ to $1{,}681$, containing 263 primes) with a zoomed $5 \times 5$ center explaining how quadratic diagonals emerge.*

There is no mystic geometry hiding in the paper—the reason is pure algebra. Each full loop around the spiral adds 8 more steps than the loop before it, so moving radially along any straight diagonal steps through values of a **quadratic polynomial** of the form $f(n) = 4n^2 + bn + c$. Horizontal and vertical lines also follow quadratics, many of which factor (like $4n^2 - 1 = (2n-1)(2n+1)$) and stay completely prime-free, creating dark lanes. Meanwhile, certain diagonals correspond to quadratics that avoid small prime factors—like Euler's famous prime-rich polynomial $4n^2 - 2n + 41$—lighting up as bright prime highways!

> **Try It Yourself (4 mins):** Write a short Python loop using `sieve_odd(30_000)` to track the Chebyshev race between $4k+1$ and $4k+3$ primes, and confirm the exact first integer $x$ where Team $4k+1$ finally pulls ahead of Team $4k+3$.

---

### 11. Special Prime Families You Will Meet Everywhere

Not all primes are treated equally by mathematicians and cryptographers. Special algebraic shapes allow dramatically faster primality tests, special security guarantees, or deep connections to open conjectures. Here is the field guide to the nine prime families you will run into throughout the rest of this book:

| Family | Form | First Few Examples | Why People Care |
|---|---|---|---|
| **Mersenne** | $M_p = 2^p - 1$ | $3, 7, 31, 127, 8191$ | Ultra-fast Lucas-Lehmer test; owns the top world records |
| **Fermat** | $F_k = 2^{2^k} + 1$ | $3, 5, 17, 257, 65537$ | Constructible regular polygons; $F_4 = 65537$ is the standard RSA exponent! |
| **Generalized Fermat (GFN)** | $b^{2^n} + 1$ ($b$ even) | $6^2+1=37$, $2524190^{2^{21}}+1$ | Owns the largest known non-Mersenne prime (13.4M digits, Oct 2025) |
| **Proth** | $k \cdot 2^n + 1$ ($k$ odd, $k < 2^n$) | $3, 5, 13, 17, 41, 97$ | Fast deterministic Proth's Theorem test; hunted on PrimeGrid |
| **Sophie Germain** | $q$ prime with $2q+1$ prime | $2, 3, 5, 11, 23, 29, 41$ | Paired with safe primes; early work on Fermat's Last Theorem |
| **Safe Prime** | $p = 2q + 1$ ($q$ Sophie Germain) | $5, 7, 11, 23, 47, 59, 83$ | Diffie-Hellman groups immune to Pohlig-Hellman subgroup attacks |
| **Twin Primes** | $(p, p+2)$ both prime | $(3,5), (5,7), (11,13), (17,19)$ | Closest possible odd primes; Twin Prime Conjecture still open |
| **Cousin Primes** | $(p, p+4)$ both prime | $(3,7), (7,11), (13,17)$ | Gap-4 prime pairs; same conjectured density as twin primes |
| **Sexy Primes** | $(p, p+6)$ both prime | $(5,11), (7,13), (11,17)$ | Named from Latin *sex* (six); roughly twice as common as twins |

A few quick gems from this table deserve special attention:

- **Fermat primes and Gauss's 17-gon:** Pierre de Fermat checked $F_0 = 3$, $F_1 = 5$, $F_2 = 17$, $F_3 = 257$, and $F_4 = 65537$, saw all five were prime, and conjectured that *every* $F_k$ is prime. Almost a century later, in 1732, Euler factored $F_5 = 2^{32} + 1 = 4{,}294{,}967{,}297 = 641 \times 6{,}700{,}417$. No Fermat prime beyond $F_4$ has ever been found (every $F_5$ through $F_{32}$ is known to be composite!). Still, $F_4 = 65537$ lives inside billions of TLS certificates today as the standard RSA public exponent $e = 2^{16} + 1$, because its binary representation `10000000000000001` has only two `1` bits—making RSA encryption blindingly fast!
- **Why sexy primes outnumber twin primes:** Between $p$ and $p+2$, one of $\{p, p+2, p+4\}$ is always divisible by $3$, so $p$ can only avoid divisibility by $3$ when $p \equiv 2 \pmod 3$. For $p$ and $p+6$, $p$ and $p+6$ share the *same* remainder modulo $3$, so *both* $p \equiv 1 \pmod 3$ and $p \equiv 2 \pmod 3$ work—doubling the opportunities!
- **Record twin and non-Mersenne primes (December 2026):** The largest known non-Mersenne prime is the Generalized Fermat prime $2524190^{2097152} + 1$ (**13,426,224 digits**, discovered October 12, 2025 via PrimeGrid). The largest known twin prime pair is $2996863034895 \times 2^{1290000} \pm 1$ (**388,342 digits**, discovered September 2016 via PrimeGrid).

> **Try It Yourself (4 mins):** Verify Euler's factorization of $F_5 = 2^{32} + 1$ in Python, and explain why for any safe prime $p = 2q + 1 > 7$, we must always have $p \equiv 11 \pmod{12}$ (hint: check what happens if $q \equiv 1 \pmod 3$). We will use that exact congruence in §29 to speed up PrimeHunter's safe-prime generator!

---

### 12. Famous Formulas That Almost Work (and Why No Polynomial Generates Only Primes)

Every newcomer to prime numbers eventually asks the million-dollar engineering question: *"Forget sieving—can't we just write down a neat formula $f(n)$ that spits out a prime for every $n = 0, 1, 2, 3, \dots$?"*

In 1772, Leonhard Euler discovered a formula that looks almost magical:

$$
f(n) = n^2 + n + 41.
$$

Plug in $n = 0 \to 41$ (prime). $n = 1 \to 43$ (prime). $n = 2 \to 47$ (prime). $n = 3 \to 53$ (prime). Keep going—ten in a row, twenty in a row, thirty in a row! Every single output from $n = 0$ through $n = 39$ is prime—**forty consecutive primes** without a single miss! Then plug in $n = 40$:

$$
f(40) = 40^2 + 40 + 41 = 40(40 + 1) + 41 = 41 \cdot 41 = 1681.
$$

Boom—composite! (And $n = 41$ gives $41^2 + 41 + 41 = 41 \cdot 43$, also composite.)

Was Euler just unlucky, or is *every* polynomial doomed to fail eventually? We can prove in five lines that no non-constant polynomial with integer coefficients can ever output only primes:

> **Theorem:** No non-constant polynomial $P(n) = c_d n^d + \cdots + c_1 n + c_0$ with integer coefficients produces prime values for all integers $n \ge 0$.
>
> **Proof:** Suppose $P(0) = c_0 = p$ is a prime (if $c_0$ is not prime, $P$ already failed at $n = 0$). Now evaluate $P$ at any multiple of $p$, say $n = k \cdot p$: $P(kp) = c_d (kp)^d + \cdots + c_1 (kp) + p = p \cdot (\text{an integer})$. So $p$ divides $P(kp)$ for *every* integer $k$! Since $P(n)$ is non-constant, $|P(kp)|$ grows arbitrarily large as $k \to \infty$, meaning it can equal $\pm p$ only finitely many times. For all larger $k$, $P(kp)$ is a proper multiple of $p$—hence **composite**. $\square$

That proof is so clean you can explain it on a napkin. Notice it is *exactly* what happened to Euler's $n^2 + n + 41$ at $n = 41$ (and even earlier at $n = 40$ because $40^2 + 40 = 40 \cdot 41$ was already divisible by $41$).

#### Wait—What About "Cheat" Prime Formulas?

Relax "polynomial" to arbitrary expressions, and three famous curiosities appear:

- **Mills's Constant (1947):** There exists $A \approx 1.30637788386308069\dots$ such that $\lfloor A^{3^n} \rfloor$ is always prime—the catch being you must already know the primes to compute enough digits of $A$.
- **Willans's Formula (1964):** Encodes Wilson's Theorem ($(k-1)! \equiv -1 \pmod k$) into a closed-form formula for $p_n$, but computing $(k-1)!$ is exponentially slower than trial division.
- **Matiyasevich's Polynomial (1970s):** A 26-variable polynomial whose *positive* outputs are precisely all primes—a logic landmark, useless for generation.

Real prime hunting relies instead on fast sieving (Part 2) and modular primality testing (Part 3).

> **Try It Yourself (4 mins):** In Python, evaluate Euler's $n^2 + n + 41$ for $n = 0$ through $n = 99$. How many of the first 100 values are prime? (You will be surprised how high the hit rate stays even after $n = 40$!)

---
## Part 3: Testing Primality — From Fermat to AKS

### 13. Modular Arithmetic & Fast Modular Exponentiation

Trial division dies around 15 digits because it tries to *find a factor* of $n$. Modern primality tests pull off an extraordinary trick: they prove whether a 1,000-digit integer is prime or composite **without ever finding a single factor**. The entire engine behind that magic is **modular arithmetic**.

If you want the full algebraic foundations, *The "Pro Enough" Guide to Discrete Math* covers congruences, groups, and rings in depth. Here is the 60-second working refresher you need right now:

> **Congruence:** We write $a \equiv b \pmod n$ ("$a$ is congruent to $b$ modulo $n$") if $a$ and $b$ leave the exact same remainder when divided by $n$—equivalently, $n$ divides $a - b$.

Think of clock arithmetic. On a 12-hour clock, $15 \equiv 3 \pmod{12}$ and $23 \equiv 11 \equiv -1 \pmod{12}$. The superpower of modular arithmetic is that addition, subtraction, and multiplication commute with taking remainders:

$$
\begin{aligned}
(a + b) \bmod n &= ((a \bmod n) + (b \bmod n)) \bmod n, \\
(a \cdot b) \bmod n &= ((a \bmod n) \cdot (b \bmod n)) \bmod n.
\end{aligned}
$$

You never have to let intermediate numbers blow up! Whenever a product gets larger than $n$, reduce it modulo $n$ immediately.

#### Binary Exponentiation (Square-and-Multiply)

Suppose you need to compute $3^{13} \bmod 17$, or in cryptography, $3^{2^{1024}} \bmod n$. Computing $3^{2^{1024}}$ first and then dividing by $n$ is physically impossible—the intermediate integer wouldn't fit in the observable universe. Instead, write the exponent in **binary** and repeatedly square!

Let's work $3^{13} \bmod 17$ step by step. In binary, $13 = 1101_2 = 8 + 4 + 1$:

$$
\begin{aligned}
3^1 &\equiv 3 \pmod{17}, \\
3^2 &\equiv 9 \pmod{17}, \\
3^4 &\equiv 9^2 = 81 = 4 \cdot 17 + 13 \equiv 13 \pmod{17}, \\
3^8 &\equiv 13^2 = 169 = 9 \cdot 17 + 16 \equiv -1 \pmod{17}.
\end{aligned}
$$

Now multiply only the powers corresponding to the `1` bits of $13 = 8 + 4 + 1$:

$$
3^{13} = 3^8 \cdot 3^4 \cdot 3^1 \equiv (-1) \cdot 13 \cdot 3 = -39 \equiv 12 \pmod{17}.
$$

Verify in Python: `pow(3, 13, 17)` returns `12`! Look at the scaling: computing $a^e \bmod n$ by binary exponentiation takes at most $2 \log_2(e)$ modular multiplications. Even when the exponent $e$ has **1,024 bits** (over 300 decimal digits!), square-and-multiply finishes in roughly 1,500 modular multiplications—under a millisecond!

Here is what Python's built-in `pow(base, exp, mod)` is doing under the hood:

```python
def mod_pow(base: int, exp: int, mod: int) -> int:
    result = 1
    base %= mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result

assert mod_pow(3, 13, 17) == pow(3, 13, 17) == 12
```

Always call built-in `pow(a, e, n)` in real Python code (never `(a ** e) % n`, which builds the giant unreduced power first and freezes your machine!).

> **Try It Yourself (3 mins):** Compute $2^{10} \bmod 11$ and $5^{11} \bmod 13$ by hand using square-and-multiply, reducing modulo $n$ after every step. Verify both with Python's `pow(base, exp, mod)`.

---

### 14. Fermat's Little Theorem & the Carmichael Number Trap

In 1640, Pierre de Fermat wrote a letter to Frénicle de Bessy stating a deceptively simple property shared by *every* prime number:

> **Fermat's Little Theorem (FLT):** If $p$ is prime and $a$ is any integer not divisible by $p$, then $a^{p - 1} \equiv 1 \pmod p$.

Check it on $p = 7$ and $a = 2$: $2^{6} = 64 = 9 \cdot 7 + 1 \equiv 1 \pmod 7$. Check it on $p = 11$ and $a = 3$: $3^{10} = 59{,}049 = 5368 \cdot 11 + 1 \equiv 1 \pmod{11}$.

Now turn the theorem around as a primality test! Given a giant odd integer $n$, pick a base like $a = 2$ and compute `pow(2, n - 1, n)`:

- If $2^{n - 1} \not\equiv 1 \pmod n$, then by Fermat's Little Theorem, $n$ is **100% guaranteed composite**! (We just proved $n$ is composite without finding a single factor!)
- If $2^{n - 1} \equiv 1 \pmod n$, then $n$ is *probably* prime—a **base-2 Fermat probable prime**.

Wait: why only *probably*? Can a composite number accidentally satisfy $2^{n - 1} \equiv 1 \pmod n$? Yes! The smallest one is **$n = 341 = 11 \times 31$**:

$$
2^{340} = (2^{10})^{34} = 1024^{34} \equiv 1^{34} = 1 \pmod{341}.
$$

Because $341$ passes base $a = 2$, it is called a **base-2 Fermat pseudoprime**. Easy fix, right? Just test a few more bases—try $a = 3$ on $341$: $3^{340} \equiv 56 \not\equiv 1 \pmod{341}$, caught red-handed!

#### The Trap: Carmichael Numbers

Meet **$n = 561 = 3 \times 11 \times 17$**, the smallest **Carmichael number**: a composite integer $n$ satisfying $a^{n - 1} \equiv 1 \pmod n$ for **every** integer $a$ with $\gcd(a, n) = 1$! Why? Each prime factor $p \in \{3, 11, 17\}$ has $(p - 1)$ dividing $n - 1 = 560$ ($2 \mid 560$, $10 \mid 560$, $16 \mid 560$). By Fermat's Little Theorem and the Chinese Remainder Theorem, $a^{560} \equiv 1 \pmod{561}$ for every coprime $a$! That is **Korselt's Criterion (1899)**: composite $n$ is Carmichael iff $n$ is square-free and $(p - 1) \mid (n - 1)$ for every prime $p \mid n$.

The first five Carmichael numbers—all verified in `code/prime_hunter.py`—are $561 = 3 \cdot 11 \cdot 17$, $1105 = 5 \cdot 13 \cdot 17$, $1729 = 7 \cdot 13 \cdot 19$ (Ramanujan's taxicab number!), $2465 = 5 \cdot 17 \cdot 29$, and $2821 = 7 \cdot 13 \cdot 31$. In 1994, Alford, Granville, and Pomerance proved there are **infinitely many** Carmichael numbers, so plain Fermat tests can never be trusted alone.

> [!CAUTION]
> **Never ship a plain Fermat primality test in production.** Even 100 random bases fail completely on Carmichael numbers unless one of your random bases happens to share a prime factor with $n$. Always use Miller-Rabin (§15) or Baillie-PSW (§16) for general integers.

> **Try It Yourself (4 mins):** Verify Korselt's Criterion by hand on $1729 = 7 \times 13 \times 19$ (check that $6$, $12$, and $18$ all divide $1728$). Then verify in Python that `pow(a, 560, 561) == 1` for every base $a \in \{2, 4, 5, 7, 8, 10, 13\}$.

---

### 15. The Miller-Rabin Primality Test

How do we unmask a master impostor like $n = 561$ without factoring it? Gary Miller (1976) and Michael Rabin (1980) noticed a second ironclad property of prime numbers that Fermat's test throws away:

> **Square Roots of 1 Modulo a Prime:** If $p$ is an odd prime, the equation $x^2 \equiv 1 \pmod p$ has **only two** solutions: $x \equiv 1$ and $x \equiv -1 \equiv p - 1 \pmod p$.

**Why?** Rewrite $x^2 \equiv 1 \pmod p$ as $(x - 1)(x + 1) \equiv 0 \pmod p$. By Euclid's Lemma (§3), since $p$ is prime, $p$ must divide $x - 1$ or $p$ must divide $x + 1$—leaving no other possibilities!

Composite numbers, by contrast, have *extra* ("nontrivial") square roots of $1$. For example, modulo $15$, $4^2 = 16 \equiv 1 \pmod{15}$, even though $4 \not\equiv \pm 1 \pmod{15}$! Whenever you square a number $x \not\equiv \pm 1 \pmod n$ and land on $1 \pmod n$, you have caught $n$ red-handed as composite!

#### How Miller-Rabin Works

Given an odd integer $n > 2$, factor out all powers of $2$ from $n - 1$:

$$
n - 1 = d \cdot 2^s \quad (d \text{ odd},\; s \ge 1).
$$

Now pick a base $a$ ($2 \le a \le n - 2$) and compute the sequence:

$$
x_0 = a^d \bmod n,\quad x_1 = x_0^2 \bmod n,\quad x_2 = x_1^2 \bmod n,\quad \dots,\quad x_s = a^{n-1} \bmod n.
$$

If $n$ is prime, then Fermat guarantees the final value $x_s$ must be $1$. Walking backward from $x_s = 1$, the first time $1$ appears must either be right at the start ($x_0 = 1$), or immediately after hitting $n - 1$ (since $-1$ is the only other square root of $1$!). Therefore, $n$ **passes** base $a$ if and only if:

1. $a^d \equiv 1 \pmod n$, **or**
2. $a^{d \cdot 2^r} \equiv n - 1 \pmod n$ for some $0 \le r \le s - 1$.

Otherwise, $a$ is called a **Miller-Rabin witness** proving $n$ is 100% composite!

```mermaid
flowchart TD
    A["Input odd n > 2, base a"] --> B["Write n - 1 = d * 2^s (d odd)"]
    B --> C["Compute x = a^d mod n"]
    C --> D{"x == 1 or x == n - 1?"}
    D -- "Yes" --> E["Passes base a (probable prime)"]
    D -- "No" --> F["Repeat s - 1 times: x = x^2 mod n"]
    F --> G{"Did x hit n - 1?"}
    G -- "Yes" --> E
    G -- "No" --> H["Composite! (a is a witness)"]
```

#### Worked Example: Catching Carmichael Number $n = 561$!

Write $n - 1 = 560 = 35 \cdot 2^4$, so $d = 35$ and $s = 4$. Pick base $a = 2$:

- $x_0 = 2^{35} \bmod 561 = 263$ (not $1$, not $560$).
- $x_1 = 263^2 \bmod 561 = 166$ (not $560$).
- $x_2 = 166^2 \bmod 561 = 67$ (not $560$).
- $x_3 = 67^2 \bmod 561 = 1$ — **BINGO!**

Look at $x_2 \to x_3$: $67^2 \equiv 1 \pmod{561}$ even though $67 \not\equiv \pm 1 \pmod{561}$! Not only did base $a = 2$ unmask $561$ immediately, $\gcd(67 - 1, 561) = \gcd(66, 561) = 33 = 3 \times 11$ even reveals factors of $561$!

#### Error Probability & Deterministic 64-Bit Proof

Rabin proved that for *any* odd composite $n$ (even a Carmichael number), **at least $3/4$** of bases $a \in [2, n-2]$ expose $n$ as composite. Running $k$ independent random bases drops the false-positive rate to at most $4^{-k} = 2^{-2k}$. At $k = 40$, that bound is $2^{-80} < 10^{-24}$—far less likely than a hardware bit-flip during the run.

Better yet, for every **64-bit unsigned integer** ($n < 2^{64} \approx 1.84 \times 10^{19}$), exhaustive computer proofs culminating with **Jim Sinclair (2011)** guarantee **zero counterexamples** for just seven bases:

```python
MR_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
```

Beware a common myth: the first 7 *prime* bases $\{2\dots 17\}$ are *not* sufficient for 64-bit integers—they fail on $341{,}550{,}071{,}728{,}321 = 10{,}670{,}053 \times 32{,}010{,}157$! Use Sinclair's 7 bases or all 12 primes up to 37.

> **Try It Yourself (5 mins):** Trace Miller-Rabin by hand on $n = 341$ ($340 = 85 \cdot 2^2$) with base $a = 2$ (hint: $2^{85} \bmod 341 = 32$). Confirm that $32^2 \equiv 1 \pmod{341}$, exposing $341$ as composite even though it fooled the base-2 Fermat test!

---

### 16. Baillie-PSW: The Unbroken Champion

Miller-Rabin with 40 random bases is already bulletproof in practice, yet real-world math libraries like **GMP**, **SymPy**, **PARI/GP**, and **Mathematica** share an even faster secret weapon for everyday integers: the **Baillie-PSW primality test**, published in 1980 by Robert Baillie, Carl Pomerance, John Selfridge, and Samuel Wagstaff Jr.

The intuition behind Baillie-PSW is brilliant defense-in-depth. A Miller-Rabin base-2 test checks arithmetic inside the multiplicative group $(\mathbb{Z}/n\mathbb{Z})^\times$ (order $p - 1$ for a prime $p$). Its rare impostors—**base-2 strong pseudoprimes**—tend to have prime factors with special structure dividing $n - 1$.

Now pair it with a completely orthogonal test: a **Strong Lucas Probable Prime Test**! Lucas sequences $U_k(P, Q)$ and $V_k(P, Q)$ generalize Fibonacci numbers ($U_k(1, -1) = F_k$). When parameters $(P, Q)$ are chosen so the discriminant $D = P^2 - 4Q$ has Jacobi symbol $\left(\frac{D}{n}\right) = -1$ (meaning $\sqrt{D}$ does not exist mod $n$), a prime $p$ satisfies $U_{p+1} \equiv 0 \pmod p$—which operates in a quadratic extension group of order **$p + 1$** instead of $p - 1$!

Baillie-PSW runs just three quick steps:

1. Check divisibility by small primes (up to say 50 or 100).
2. Run **one** base-2 Miller-Rabin test (checking order $n - 1$).
3. Run **one** strong Lucas probable prime test using Selfridge's parameter selection $D \in \{5, -7, 9, -11, 13, \dots\}$ (checking order $n + 1$).

Why is this combination so uncannily strong? The composites that accidentally satisfy the $n - 1$ condition and the composites that accidentally satisfy the $n + 1$ condition are **negatively correlated**—trying to build a composite that fools both pulls its prime factors in opposite algebraic directions!

After **more than 46 years** of scrutiny—including exhaustive verification of every single integer up to **$2^{64}$** (by Nicely, Gilchrist, and Feitsma & Galway) and targeted adversarial searches far beyond—**not a single Baillie-PSW counterexample has ever been found.** Pomerance gave a heuristic argument in 1984 suggesting infinitely many counterexamples probably exist somewhere above $10^{10{,}000}$, and a \$620 prize offered by Pomerance, Selfridge, and Wagstaff (later raised by others) for the first counterexample remains unclaimed!

> [!TIP]
> **When to use Baillie-PSW vs. Miller-Rabin:** For general software where you want fast deterministic primality up to $2^{64}$, 7-base Sinclair Miller-Rabin is 15 lines of pure Python and 100% proven. For huge arbitrary numbers inside libraries like GMP or SymPy, Baillie-PSW runs as fast as ~3 Miller-Rabin rounds with zero known counterexamples; for cryptographic key generation, libraries typically pair Baillie-PSW (or Miller-Rabin) with extra random Miller-Rabin rounds to protect against adversarial inputs.

---

### 17. Primality Certificates: Proving Primality Fast

Probabilistic tests like Miller-Rabin can prove a number is *composite* beyond doubt (a single witness settles it), but when they say "probably prime" on a 500-digit integer, a skeptic can still ask: *"Okay, the error rate is $10^{-24}$—but can you hand me a mathematical **proof** that anyone can verify in milliseconds?"*

Yes! That proof is called a **primality certificate**. Just like a Sudoku solution—hard to find, instant to check—a primality certificate lets one computer work hard to construct a compact proof object, and lets anyone else verify 100% mathematical primality in a blink.

#### 1. Pocklington's Theorem & Proth's Theorem (The $n - 1$ Family)

If you know the full prime factorization of $n - 1$ (Pratt certificate, 1975)—or even just a factored part $F > \sqrt{n}$ of $n - 1$ (**Pocklington's Theorem, 1914**)—you can prove $n$ is prime in one modular exponentiation!

The cleanest special case is **Proth's Theorem (1878)** for **Proth numbers** $N = k \cdot 2^n + 1$ with $k$ odd and $k < 2^n$:

> **Proth's Theorem:** A Proth number $N = k \cdot 2^n + 1$ ($k$ odd, $k < 2^n$) is **prime** if and only if there exists an integer $a$ such that $a^{(N - 1)/2} \equiv -1 \pmod N$.

Look how effortless that certificate is! Take $N = 3 \cdot 2^4 + 1 = 49$? No, try $N = 3 \cdot 2^2 + 1 = 13$ ($k = 3 < 4$). Pick $a = 2$: $2^6 = 64 = 5 \cdot 13 - 1 \equiv -1 \pmod{13}$ — **proven prime!** Or take a 9-million-digit Proth prime found on PrimeGrid: the certificate is literally a single small integer like `a = 5`! Anyone can run one modular exponentiation `pow(5, (N-1)//2, N) == N - 1` and verify 100% primality.

#### 2. ECPP (Elliptic Curve Primality Proving)

For general primes where $N - 1$ cannot be factored, Goldwasser-Kilian (1986) and Atkin-Morain invented **ECPP**. Instead of one fixed group of order $N - 1$, ECPP samples random **elliptic curves** over $\mathbb{Z}/N\mathbb{Z}$ with group orders $m \approx N + 1 \pm 2\sqrt{N}$ until $m$ factors into small primes times one smaller probable prime $q < N/2$. Proving $N$ prime reduces recursively to proving $q$ prime, producing a compact verifiable certificate in heuristic $\tilde{O}((\log N)^4)$ time—certifying general primes past **50,000 digits**!

```mermaid
flowchart TD
    A["Need to test primality of n"] --> B{"Is n < 2^64?"}
    B -- "Yes" --> C["7-base Deterministic Miller-Rabin (100% proof, microseconds)"]
    B -- "No" --> D{"Special form: 2^p - 1 or k*2^n + 1?"}
    D -- "Mersenne 2^p - 1" --> E["Lucas-Lehmer / Fermat PRP + Pietrzak"]
    D -- "Proth k*2^n + 1" --> F["Proth's Theorem (100% proof)"]
    D -- "General giant n" --> G{"Need formal proof certificate?"}
    G -- "No (crypto/apps)" --> H["Baillie-PSW + 40-round Miller-Rabin"]
    G -- "Yes (math record)" --> I["ECPP (Primo / CM) Certificate"]
```

> **Try It Yourself (4 mins):** Use Proth's Theorem to prove $N = 5 \cdot 2^4 + 1 = 81$ fails (it's $9^2$!) while $N = 3 \cdot 2^6 + 1 = 193$ is prime by finding a witness $a \in \{2, 3, 5\}$ satisfying $a^{(N-1)/2} \equiv -1 \pmod N$. Verify in Python with `pow()`.

---

### 18. The AKS Primality Test: Theory vs. Practice

For decades, computer scientists faced an embarrassing theoretical gap. Every fast *deterministic* primality test either required special shapes (Lucas-Lehmer, Proth), assumed an unproven conjecture (Miller's deterministic test assumed the Generalized Riemann Hypothesis), or had slightly super-polynomial runtime (APR-CL). Meanwhile, fast general tests (Miller-Rabin) used randomness. Nobody knew whether the decision problem **PRIMES** ("given $n$ in binary, is $n$ prime?") lived in complexity class **P**—solvable deterministically in polynomial time with zero unproven assumptions.

In August 2002, Manindra Agrawal and two undergraduate students at IIT Kanpur—Neeraj Kayal and Nitin Saxena—shocked the world with a nine-page paper titled *"PRIMES is in P"*.

Their starting point is a polynomial generalization of Fermat's Little Theorem:

> **Freshman's Dream Characterization:** An integer $n \ge 2$ is prime if and only if, as polynomials in $X$, $(X + a)^n \equiv X^n + a \pmod n$ for any $a$ coprime to $n$.

Why? By the Binomial Theorem, $(X + a)^n = X^n + \binom{n}{1} a X^{n-1} + \cdots + \binom{n}{n-1} a^{n-1} X + a^n$. When $n$ is prime, $n$ divides every middle binomial coefficient $\binom{n}{k}$ ($1 \le k \le n-1$), so all middle terms vanish mod $n$, and $a^n \equiv a \pmod n$ by Fermat's Little Theorem! When $n$ is composite, at least one middle coefficient fails to vanish.

The problem with checking that identity directly is that $(X + a)^n$ has **$n + 1$ terms**—exponential in the bit length $\log_2 n$! AKS's genius breakthrough was proving you can shrink the polynomial by taking remainders modulo $X^r - 1$ for a carefully chosen small integer $r \approx (\log_2 n)^5$, and check the congruence for only $\approx \sqrt{r} \log_2 n$ values of $a$:

$$
(X + a)^n \equiv X^n + a \pmod{X^r - 1,\; n}.
$$

With later improvements by Lenstra and Pomerance, AKS runs deterministically in $\tilde{O}((\log n)^6)$ time—unconditionally polynomial! It rightly won the Gödel Prize and Fulkerson Prize.

#### So Why Does Almost Nobody Run AKS in Production?

Look closely at that exponent $(\log n)^6$ versus Miller-Rabin's $(\log n)^3$ (or $\tilde{O}((\log n)^2)$ with FFT) and ECPP's $\tilde{O}((\log n)^4)$:

| Algorithm | Deterministic? | Unconditional? | Asymptotic Time | Practical Speed (1,024-bit $n$) |
|---|---|---|---|---|
| Trial Division | Yes | Yes | $O(\sqrt{n})$ | Longer than age of universe |
| Miller-Rabin ($k=40$) | Probabilistic | Yes | $\tilde{O}(k \log^2 n)$ | ~1–2 milliseconds |
| Baillie-PSW | Heuristic | No known fails | $\tilde{O}(\log^2 n)$ | < 0.5 milliseconds |
| ECPP | Proof output | Yes (verified) | $\tilde{O}(\log^4 n)$ | Seconds (minutes at 10K digits) |
| **AKS** | **Yes** | **Yes** | $\tilde{O}(\log^6 n)$ | **Hours to years** (huge constants!) |

For a 1,024-bit cryptographic prime, $(\log_2 n)^6 \approx 1024^6 \approx 10^{18}$ operations—millions of times slower than Miller-Rabin or ECPP! AKS is a monument of theoretical computer science, not a replacement for Miller-Rabin in OpenSSL or Lucas-Lehmer in GIMPS. Knowing *both* why AKS matters theoretically and why engineers skip it in production is pure "pro enough" wisdom.

---

## Part 4: How Modern Mathematicians Hunt Giant Primes

### 19. Why Mersenne Numbers Own the Record Books

Look at the leaderboard of the ten largest known prime numbers on Earth as of December 2026: **nine of the top ten** are Mersenne primes, and the reigning world record—$M_{136279841} = 2^{136{,}279{,}841} - 1$, boasting **41,024,320 decimal digits**—is more than **three times longer** than the largest known non-Mersenne prime ($2524190^{2097152} + 1$, with 13,426,224 digits).

Why do numbers of the form $M_p = 2^p - 1$ dominate giant prime hunting so completely?

First, a crucial necessary condition: **if $2^n - 1$ is prime, then $n$ itself MUST be prime.** Why? Suppose $n = a \cdot b$ is composite ($a, b > 1$). Remember the high-school algebra identity $x^b - 1 = (x - 1)(x^{b-1} + x^{b-2} + \cdots + 1)$ and substitute $x = 2^a$:

$$
2^{ab} - 1 = (2^a - 1)\left(2^{a(b-1)} + 2^{a(b-2)} + \cdots + 2^a + 1\right).
$$

Both factors are strictly greater than $1$, so $2^{ab} - 1$ is automatically composite! For example, $2^{15} - 1 = 32{,}767$ is divisible by both $2^3 - 1 = 7$ and $2^5 - 1 = 31$ ($32767 = 7 \times 31 \times 151$).

Be careful—the converse is **false**! Having a prime exponent $p$ does *not* guarantee $M_p$ is prime. Check the first few prime exponents:

- $M_2 = 2^2 - 1 = 3$ (prime)
- $M_3 = 2^3 - 1 = 7$ (prime)
- $M_5 = 2^5 - 1 = 31$ (prime)
- $M_7 = 2^7 - 1 = 127$ (prime)
- $M_{11} = 2^{11} - 1 = 2047 = 23 \times 89$ (**composite!**)

#### A 90-Second History of Mersenne Hunting

In 1644, Marin Mersenne claimed $M_p$ is prime for $p \in \{2, 3, 5, 7, 13, 17, 19, 31, 67, 127, 257\}$—missing three ($61, 89, 107$) and including two composites ($67, 257$). In 1903, **Frank Nelson Cole** famously walked to an AMS chalkboard in silence, computed $2^{67} - 1$ on the left and $193{,}707{,}721 \times 761{,}838{,}257{,}287$ on the right to the exact same 21 digits, and sat down to a standing ovation ("three years of Sundays").

In the computer era, Mersenne numbers ran away with the records for three reasons: (1) $2^p - 1$ is $p$ binary ones, turning modulo reduction into a bit-shift and addition; (2) Lucas-Lehmer (§20) proves primality in $p - 2$ squarings; and (3) Crandall-Fagin IBDWT (§21) multiplies modulo $2^p - 1$ at half the FFT length of general integers.

![Log-scale timeline of the largest known prime from 1952 to 2026 showing EFF prize thresholds and the 2024 GPU era](figures/fig04_mersenne_record_timeline.svg)

*Figure 4. Record prime decimal digits from SWAC (1952) through Cray supercomputers, 28 years of GIMPS volunteer CPUs, and Luke Durant's 41-million-digit GPU breakthrough in October 2024, alongside the October 2025 non-Mersenne record (13.4M digits) and EFF prize milestones.*

As of December 2026, only **52 Mersenne primes** are known in all of human history! Even though mathematicians strongly conjecture there are infinitely many (heuristics suggest roughly $e^\gamma \ln 2 \approx 1.23$ new Mersenne primes each time the exponent $p$ doubles), proving infinitely many Mersenne primes exist remains completely open.

> **Try It Yourself (3 mins):** Use the factorization identity $2^{ab} - 1 = (2^a - 1)(\cdots)$ to find two obvious divisors of $M_{21} = 2^{21} - 1$ without a computer, then factor $M_{21}$ completely in Python.

---

### 20. The Lucas-Lehmer Test: One Loop to Prove 41 Million Digits

How do you prove a 41-million-digit integer is 100% prime? You don't factor $M_p - 1$, you don't run ECPP, and you don't need random bases. You run one astonishingly simple loop invented by Édouard Lucas in 1878 and refined by Derrick Henry Lehmer in 1930:

> **Lucas-Lehmer Test (LLT):** Let $p$ be an odd prime and $M_p = 2^p - 1$. Define the sequence $S_0 = 4$ and $S_{k+1} = (S_k^2 - 2) \bmod M_p$. Then $M_p$ is **prime** if and only if $S_{p - 2} \equiv 0 \pmod{M_p}$.

Stop and stare at that. One starting number ($4$), one tiny recurrence (square, subtract $2$, reduce modulo $M_p$), repeated $p - 2$ times, checking whether the final residue is $0$! And it is **if and only if**—100% deterministic, zero false positives, zero false negatives!

#### Worked Examples by Hand

**Example 1: $p = 5$, $M_5 = 2^5 - 1 = 31$ (need $p - 2 = 3$ steps, stopping at $S_3$):**

- $S_0 = 4$
- $S_1 = (4^2 - 2) \bmod 31 = 14$
- $S_2 = (14^2 - 2) \bmod 31 = 194 \bmod 31 = 8$ (since $6 \times 31 = 186$, $194 - 186 = 8$)
- $S_3 = (8^2 - 2) \bmod 31 = 62 \bmod 31 = \mathbf{0}$ $\implies$ **$M_5 = 31$ is 100% PRIME!**

**Example 2: $p = 7$, $M_7 = 2^7 - 1 = 127$ (need $p - 2 = 5$ steps):**

- $S_0 = 4$
- $S_1 = 14$
- $S_2 = (14^2 - 2) \bmod 127 = 194 \bmod 127 = 67$
- $S_3 = (67^2 - 2) \bmod 127 = 4487 \bmod 127 = 42$
- $S_4 = (42^2 - 2) \bmod 127 = 1762 \bmod 127 = 111$
- $S_5 = (111^2 - 2) \bmod 127 = 12319 \bmod 127 = \mathbf{0}$ $\implies$ **$M_7 = 127$ is 100% PRIME!**

**Example 3: $p = 11$, $M_{11} = 2047$ (composite! Need $S_9$):**
Running the loop gives $S_0 = 4, S_1 = 14, S_2 = 194, \dots, S_9 = 1736 \neq 0$ $\implies$ **$M_{11}$ is COMPOSITE!**

#### Why Does It Work? & the Bit-Shift Modulo Trick

Under the hood, $S_k$ computes $(2 + \sqrt{3})^{2^k} + (2 - \sqrt{3})^{2^k} \pmod{M_p}$ inside $\mathbb{Z}[\sqrt{3}]$: squaring doubles the exponent every iteration, testing the pure power-of-2 group order $M_p + 1 = 2^p$.

Better yet, we skip division completely! Because $2^p \equiv 1 \pmod{2^p - 1}$, splitting $x$ into its low $p$ bits (`x & m`) and high bits (`x >> p`) gives $x \equiv (\text{high}) + (\text{low}) \pmod{M_p}$—the binary twin of base-10 "casting out nines"!

```python
def lucas_lehmer(p: int) -> bool:
    if p == 2:
        return True
    m = (1 << p) - 1
    s = 4
    for _ in range(p - 2):
        sq = s * s
        s = (sq & m) + (sq >> p)
        if s >= m:
            s -= m
        s -= 2
        if s < 0:
            s += m
    return s == 0

print("M_127 prime?", lucas_lehmer(127))    # True
print("M_1279 prime?", lucas_lehmer(1279))  # True (386-digit prime in ~10 ms!)
```

> **Try It Yourself (4 mins):** Compute $S_0$ through $S_4$ for $p = 7$ ($M_7 = 127$) using the bit-shift trick (`(sq & 127) + (sq >> 7)`) instead of `% 127` in Python, and confirm you get $S_5 = 0$. What happens if you accidentally pass a *composite* odd exponent like $p = 9$ into `lucas_lehmer(9)`?

---

### 21. Multiplying 41-Million-Digit Numbers: FFT & IBDWT

Hold on! Look at the Lucas-Lehmer loop for $M_{136279841}$:

- Each variable $s$ is a **41-million-digit** integer (about **17 megabytes** of binary bits!).
- You have to **square** that 17-megabyte number **136,279,839 times in a row**!

How on Earth can a GPU finish 136 million squarings of a 41-million-digit number in a couple of days instead of a million years?

Look at what happens with ordinary grade-school ("schoolbook") multiplication: multiplying two $n$-digit numbers takes $O(n^2)$ digit-by-digit multiplications. At $n = 4.1 \times 10^7$ digits, $n^2 \approx 1.7 \times 10^{15}$ operations **per single squaring**—and multiplying that by $1.36 \times 10^8$ iterations gives $2 \times 10^{23}$ operations! Even a top supercomputer would need centuries.

#### Climbing the Multiplication Ladder

1. **Karatsuba (1960), $O(n^{1.585})$:** Splits each integer in half using 3 half-size products instead of 4 (used natively by Python above ~1,000 bits).
2. **Toom-Cook, $O(n^{1.465})$ and lower:** 3-way or $k$-way splits for medium-large integers.
3. **FFT Multiplication (Schönhage-Strassen 1971, Harvey-van der Hoeven 2019), $O(n \log n)$:** Treats an integer's limbs as polynomial coefficients; multiplying integers becomes polynomial convolution, which an FFT turns into elementwise multiplication in the frequency domain!

At 41 million digits, a length-$2^{23}$ FFT (~64 MB) finishes in milliseconds on a GPU—roughly **100 million times** faster than schoolbook multiplication.

#### Crandall & Fagin's IBDWT (1994)

Ordinary FFT multiplication must zero-pad to double length ($2N$) to prevent wrap-around. For $M_p = 2^p - 1$, wrap-around *is* reduction modulo $2^p - 1$! Richard Crandall and Barry Fagin's **Irrational Base Discrete Weighted Transform (IBDWT)** packs $p$ bits into $N$ variable-width limbs ($\lfloor p/N \rfloor$ or $\lceil p/N \rceil$ bits) and multiplies limb $j$ by irrational weight $2^{\lceil jp/N \rceil - jp/N}$ before the FFT, giving exact cyclic convolution modulo $2^p - 1$ at length $N$.

![Log-log scaling comparison of Schoolbook, Karatsuba, and FFT/IBDWT multiplication alongside the five-stage IBDWT squaring loop](figures/fig06_fft_ibdwt_multiplication.svg)

*Figure 5. Left: why $O(n^2)$ schoolbook and $O(n^{1.585})$ Karatsuba collapse while $O(n \log n)$ FFT/IBDWT scales effortlessly to 41 million digits. Right: the five-stage IBDWT squaring loop that performs exact modular reduction mod $2^p - 1$ for free.*

Floating-point FFT limbs carry tiny fractional rounding errors, so Prime95, Mlucas, and GpuOwl monitor the **maximum round-off error** on every iteration. As long as it stays safely below `0.40` (well clear of the `0.50` rounding boundary), `round()` recovers the **100% exact** integer; if error nears `0.40`, the client automatically steps up to a larger FFT length $N$.

---

### 22. The GIMPS Multi-Stage Funnel

Running an FFT primality test on a 136-million-bit exponent still burns hours of expensive GPU time (or weeks of CPU time). And remember how sparse Mersenne primes are: out of tens of thousands of prime exponents around $136{,}000{,}000$, **almost every single one is composite**!

If you jumped straight to Lucas-Lehmer or Fermat PRP on every candidate, you'd throw away more than half of the world's donated compute cycles testing numbers that have tiny divisors you could have spotted in seconds. Instead, GIMPS runs every candidate exponent $p$ through a ruthless **multi-stage elimination funnel**:

![Five-stage GIMPS giant prime funnel from prime exponent filter through trial factoring, Pollard p-1/ECM, Fermat PRP with Gerbicz/Pietrzak, to Lucas-Lehmer verification](figures/fig05_giant_prime_pipeline.svg)

*Figure 6. The GIMPS elimination funnel: cheap modular filters discard more than half of all Mersenne candidates before a single full-size FFT primality test runs.*

Let's walk through the three cheap pre-filters before the main event:

#### Stage 1: Prime Exponent Filter
Skip all composite exponents immediately (§19).

#### Stage 2: Mersenne Trial Factoring (TF)
Here is another gem proved by Leonhard Euler: every prime divisor $q$ of $M_p = 2^p - 1$ (for odd prime $p$) must obey **two** tight algebraic handcuffs:

1. **$q = 2kp + 1$** for some positive integer $k \ge 1$ (by Fermat's Little Theorem and Lagrange's Theorem, the multiplicative order of $2$ mod $q$ is $p$, so $p \mid (q - 1)$, and since $q$ is odd, $2p \mid (q - 1)$).
2. **$q \equiv 1 \text{ or } 7 \pmod 8$** (because $2^{(p+1)/2}$ squared is $2^{p+1} \equiv 2 \pmod q$, meaning $2$ is a quadratic residue modulo $q$, which by Quadratic Reciprocity happens iff $q \equiv \pm 1 \pmod 8$).

Think about what those two rules do for $p = 136{,}279{,}841$! Instead of testing every odd integer $3, 5, 7, \dots$, you jump forward in giant strides of $2p = 272{,}559{,}682$—skipping **99.9999996%** of all integers—and discard half of *those* using `q & 7 in (1, 7)`! To check if a surviving $q$ divides $2^p - 1$, you never even construct $2^p - 1$: you just compute `pow(2, p, q) == 1` in 64–96 bit integer arithmetic!

On modern GPUs (running `mfaktc` or `mfakto`), trial factoring tests every possible factor up to $2^{75}$–$2^{84}$ and **eliminates over 50% of all candidate exponents** at a tiny fraction of the cost of a primality test! (Even in our mini Python hunter in §28, a tiny 2,000-step trial-factor filter eliminates **283 out of 601** odd prime exponents $\le 4423$—47% gone instantly!)

#### Stage 3: Pollard's $p - 1$ and Elliptic Curve Method (ECM)
To catch medium divisors (25 to 60 digits) beyond GPU trial factoring, GIMPS runs **Pollard's $p - 1$** (which extracts any factor $q$ whose $q - 1$ is **$B$-smooth** via $\gcd(2^E - 1, M_p)$) and **ECM** (Hendrik Lenstra, 1987, which replaces $q - 1$ with the order of random elliptic curves modulo $q$ so any smooth curve order reveals $q$). Only survivors graduate to Stage 4.

> **Try It Yourself (4 mins):** Using Euler's two rules ($q = 2kp + 1$ and $q \equiv \pm 1 \pmod 8$), find the smallest prime factor of $M_{23} = 2^{23} - 1 = 8{,}388{,}607$ by hand on your very first valid candidate $k = 1$! Verify with `pow(2, 23, q) == 1` in Python.

---

### 23. Fermat PRP, Gerbicz Error Checking & Pietrzak Proofs

For the first twenty-two years of GIMPS (1996–2018), Stage 4 was always the **Lucas-Lehmer test**, and there was a brutal operational catch: **hardware is not infallible.**

When a PC or GPU executes 136 million consecutive 64-MB FFT squarings over several days, a single slightly overclocked memory cell, voltage droop, thermal hiccup, or cosmic-ray bit-flip in iteration #47,123,882 turns the entire rest of the calculation into useless static—producing a false "composite" residue that could silently **throw away a world-record prime**! Historically, GIMPS had only one defense: run the *entire* Lucas-Lehmer test twice on two completely different volunteers' machines (Double-Checking, DC), burning **2x the world's compute** on every single exponent!

Between 2017 and 2020, two mathematical breakthroughs transformed GIMPS forever—and ironically prompted GIMPS to switch its primary search from Lucas-Lehmer back to a **base-3 Fermat Probable Prime (PRP) test**!

Wait—why switch from deterministic Lucas-Lehmer to probabilistic Fermat PRP ($3^{M_p - 1} \equiv 1 \pmod{M_p}$)? Isn't Fermat fooled by Carmichael numbers? Remember §14: Mersenne numbers $2^p - 1$ with prime $p$ are almost never Carmichael numbers, and the probability of a large composite Mersenne number passing base-3 Fermat PRP is astronomically tiny (and any PRP hit is *always* followed immediately by a full deterministic Lucas-Lehmer proof!). The real reason for switching is that **squaring $3$ is multiplicative**, whereas Lucas-Lehmer's "$-2$" breaks multiplicativity—and multiplicativity unlocks two superpowers:

#### 1. Gerbicz Error Checking (2017) & 2. Pietrzak Proofs (2018)

Because repeated squaring $u \leftarrow u^2 \bmod M_p$ is purely multiplicative—$(a \cdot b)^{2^L} = a^{2^L} \cdot b^{2^L}$—**Robert Gerbicz's** rolling shadow product detects **any single hardware bit-flip** every few minutes with under **0.2% overhead**, rolling back only one checkpoint block instead of days of work.

Once finished, **Krzysztof Pietrzak's Verifiable Delay Function (VDF) proof** compresses 8–10 saved checkpoints using Fiat-Shamir hashes into a compact proof file that a second volunteer verifies in just **0.5%–1%** of the original runtime—replacing full 100% double-checks and effectively doubling GIMPS's global search throughput!

```mermaid
sequenceDiagram
    participant GPU as Volunteer GPU (PRPLL / GpuOwl)
    participant CHK as Gerbicz Self-Check
    participant SRV as GIMPS PrimeNet Server
    participant VER as Proof Verifier (1% cost)

    GPU->>GPU: Square 3^(2^k) mod M_p via IBDWT FFT
    GPU->>CHK: Check shadow invariant every L steps
    CHK-->>GPU: OK (or roll back 1 block on bit-flip!)
    GPU->>SRV: Submit PRP residue + Pietrzak proof file
    SRV->>VER: Dispatch compact proof verification
    VER-->>SRV: Proof valid (99% compute saved!)
    Note over SRV: Only if residue == 9 (PRP hit!) -> Full Lucas-Lehmer Proof
```

Together, Gerbicz error checking and Pietrzak proofs effectively **doubled GIMPS's global search capacity overnight**—letting GPUs blaze forward into uncharted 136-million-bit territory while cutting double-checking overhead by ~99%!

---

### 24. The GPU Era, PrimeGrid & How to Join Safely

All of those breakthroughs converged on **October 12, 2024**.

For 28 unbroken years since GIMPS launched in 1996, every world-record prime had been discovered on CPUs running Prime95 or Mlucas. Former NVIDIA engineer **Luke Durant** saw that modern data-center GPUs—running Mihai Preda's open-source **PRPLL** (an evolution of **GpuOwl**)—could blaze through IBDWT Fermat PRP tests with Gerbicz checking and Pietrzak proofs at unprecedented speed. Durant assembled a cloud supercomputer spanning thousands of server GPUs across 24 data-center regions in 17 countries.

On October 11–12, 2024, an **NVIDIA A100 GPU** in Dublin, Ireland reported a probable prime hit on $M_{136279841} = 2^{136{,}279{,}841} - 1$. Hours later, on October 12, an **NVIDIA H100 GPU** in San Antonio, Texas confirmed the result with a Lucas-Lehmer test. Independent CPU double-checks quickly followed—**Aaron Blosser** on **Prime95** and **Serge Batalov** on **Mlucas**—and on **October 21, 2024**, GIMPS announced the 52nd known Mersenne prime: **41,024,320 decimal digits**, shattering the six-year-old record of $M_{82589933}$ (24,862,048 digits, discovered December 2018 by Patrick Laroche) by over 16 million digits!

> [!NOTE]
> **Provisional rank note (December 2026):** As of December 2026, $M_{82589933}$ is fully verified as the **51st** Mersenne prime (every smaller prime exponent has been tested and verified). $M_{136279841}$ holds the **provisional 52nd rank** while GIMPS finishes double-checking the remaining exponents between $82{,}589{,}933$ and $136{,}279{,}841$—if another Mersenne prime turns up inside that gap, $M_{136279841}$ would simply shift to 53rd (or higher) while staying the largest known prime!

#### Beyond Mersenne: PrimeGrid & Non-Mersenne Giants

GIMPS hunts exclusively Mersenne numbers. What about *other* giant prime families—Proth primes ($k \cdot 2^n + 1$), Cullen/Woodall primes, Sierpiński/Riesel problems, Twin Primes, and Generalized Fermat Numbers ($b^{2^n} + 1$)? That is the turf of **PrimeGrid** (`primegrid.com`), a volunteer distributed computing project running on **BOINC** using specialized FFT engines like **LLR2** and **Genefer**.

On **October 12, 2025** (exactly one year to the day after $M_{136279841}$!), PrimeGrid volunteer *tng* discovered the Generalized Fermat prime:

$$
2524190^{2{,}097{,}152} + 1 \quad (2524190^{2^{21}} + 1),
$$

which has **13,426,224 decimal digits**—the **largest known non-Mersenne prime** as of December 2026 and the 6th largest known prime overall on Chris Caldwell's PrimePages (`t5k.org`)!

#### The EFF Cooperative Computing Awards (December 2026 Status)

To spur distributed mathematics, the Electronic Frontier Foundation (EFF) created four cash prizes for the first verified primes crossing major digit thresholds:

| Prize Milestone | Award | Status (December 2026) |
|---|---|---|
| First **1,000,000-digit** prime | \$50,000 | **Claimed (2000)** — GIMPS / Nayan Hajratwala ($M_{6972593}$, 2.1M digits) |
| First **10,000,000-digit** prime | \$100,000 | **Claimed (2009)** — GIMPS / UCLA ($M_{43112609}$, 13.0M digits) |
| First **100,000,000-digit** prime | \$150,000 | **Unclaimed** — requires prime exponent $p \ge 332{,}192{,}831$ |
| First **1,000,000,000-digit** prime | \$250,000 | **Unclaimed** — requires prime exponent $p \ge 3{,}321{,}928{,}097$ |

#### How to Join GIMPS or PrimeGrid Safely

Anyone can volunteer idle compute at `mersenne.org` (Prime95 / Mlucas / PRPLL) or `primegrid.com` (BOINC), and GIMPS awards \$3,000 for new Mersenne primes under 100M digits. Follow four practical safeguards:

1. **Protect thin laptops:** AVX-512/FMA FFT kernels push silicon harder than any game; run 24/7 work on well-cooled desktops or cap laptop usage to 25–50% of cores.
2. **Watch thermals and power:** Keep temps under 80 °C and budget electricity (a 250 W GPU 24/7 draws ~180 kWh/month).
3. **Match hardware to work:** Spare GPUs excel at GIMPS Trial Factoring (`mfaktc`/`mfakto`), PRPLL, or PrimeGrid Genefer; quiet CPUs shine at Pietrzak proof verification and ECM.
4. **Keep RAM stock-stable:** Unstable overclocks waste power triggering Gerbicz rollbacks.

> **Try It Yourself (3 mins):** Calculate the minimum prime exponent $p$ needed for a Mersenne prime $M_p = 2^p - 1$ to win the unclaimed **\$150,000 EFF prize** (100,000,000 decimal digits) and the **\$250,000 EFF prize** (1,000,000,000 decimal digits) using $p > (D - 1) / \log_{10}(2)$ in Python.

---
## Part 5: Running Project — Building "PrimeHunter" in Python

### 25. Project Architecture & the Cache-Friendly Segmented Sieve

Reading algorithms in a vacuum only gets you halfway to "pro enough." In this part, we build **PrimeHunter** (`code/prime_hunter.py`)—a clean, self-contained, zero-dependency Python 3 toolkit that puts every major idea from Parts 1–4 to work on real problems:

1. **Segmented L1-cache sieve** (§25) for counting and streaming millions of primes in milliseconds.
2. **Mersenne trial-factor pre-screener** (§26) using Euler's $q = 2kp + 1$ and $q \equiv \pm 1 \pmod 8$ rules.
3. **Deterministic 64-bit & arbitrary-size Miller-Rabin engine** (§27) immune to Carmichael numbers and strong pseudoprimes.
4. **Lucas-Lehmer Mersenne hunter** (§28) that reproduces the first 20 Mersenne primes up to 1,332-digit $M_{4423}$ live on your laptop in under 3 seconds.
5. **Cryptographic & safe-prime generator** (§29) backed by `secrets`.
6. **Automated verification & benchmark harness** (§30) comparing our toolkit against textbook algorithms and GIMPS scale.

```mermaid
flowchart LR
    A["segmented_sieve (L1 Cache)"] --> B["Prime Exponents p <= 4423"]
    B --> C["mersenne_trial_factor (q = 2kp + 1)"]
    C -- "47% eliminated cheaply" --> D["Discard Composite"]
    C -- "Survivors" --> E["lucas_lehmer (Bit-Shift Mod)"]
    E --> F["20 Verified Mersenne Primes"]
    G["secrets.randbits"] --> H["is_prime_64 / is_probable_prime"]
    H --> I["Safe Cryptographic Primes"]
```

Let's start with the foundation: `sieve_simple` (for small ranges up to $\sqrt{N}$) and `segmented_sieve` (for arbitrarily large ranges without blowing up RAM or CPU cache).

```python
import math
from typing import Iterator

def sieve_simple(limit: int) -> list[int]:
    if limit < 2:
        return []
    if limit == 2:
        return [2]
    size = (limit // 2) + 1
    is_prime = bytearray(b"\x01") * size
    is_prime[0] = 0
    for p in range(3, math.isqrt(limit) + 1, 2):
        if is_prime[p >> 1]:
            start = (p * p) >> 1
            is_prime[start::p] = bytearray(len(is_prime[start::p]))
    primes = [2]
    primes.extend(
        2 * i + 1 for i in range(1, size)
        if is_prime[i] and 2 * i + 1 <= limit
    )
    return primes
```

Now look at how `segmented_sieve(limit, segment_size=32768)` reuses a tiny 32 KB `bytearray` window across the entire range `[3, limit]`:

```python
def segmented_sieve(limit: int, segment_size: int = 32768) -> Iterator[int]:
    if limit < 2:
        return
    yield 2
    if limit < 3:
        return

    root = math.isqrt(limit)
    base_primes = [p for p in sieve_simple(root) if p > 2]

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

        for idx, flag in enumerate(seg):
            if flag:
                yield low + 2 * idx
        low = high + 2
```

Notice the subtle detail inside the `start < low` block:

- First we round `low` up to the first multiple of `p`: `low + (p - rem)` (unless `low` is already divisible by `p`).
- If that multiple happens to be **even**, we add `p` once more so `start` is guaranteed **odd** (remember our segment stores odd numbers only!).
- Finally, `(start - low) >> 1` converts the odd integer directly into its byte index inside `seg`, and Python's C-level slice assignment `seg[offset::p] = ...` zeroes every `p`-th odd entry across the 32 KB window in one tight burst!

If you only want to *count* primes without even constructing Python `int` objects for each prime, `count_primes_segmented(limit)` replaces the `yield` loop with `total += sum(seg)`—counting all **664,579 primes up to 10,000,000** in just **36.4 milliseconds**!

> **Try It Yourself (4 mins):** Run `count_primes_segmented(1_000_000, segment_size=...)` from `code/prime_hunter.py` with `segment_size` set to `1024`, `32768`, and `524288`. Observe how the timing changes as the window fits inside vs. spills outside L1 cache.

---

### 26. Building the Mersenne Trial-Factor Pre-Screener

Next, let's code Stage 2 of our mini-GIMPS pipeline: testing whether $M_p = 2^p - 1$ has a small prime factor $q$ before we ever run Lucas-Lehmer!

Recall Euler's two rules from §22:

1. Every factor $q$ of $2^p - 1$ (for odd prime $p$) has the form $q = 2kp + 1$.
2. Every factor satisfies $q \equiv 1 \text{ or } 7 \pmod 8$ (`(q & 7) in (1, 7)`).

Before writing the loop, let's dodge a **classic real-world bug** that trips up almost everyone who codes a Mersenne trial-factorer for the first time! What happens when $p = 3$ ($M_3 = 7$) and $k = 1$?

$$
q = 2(1)(3) + 1 = 7 = M_3!
$$

Sure enough, `pow(2, 3, 7) == 1`! Without a ceiling check, your pre-screener proudly declares that $7$ divides $M_3 = 7$—and **throws away the actual Mersenne primes $M_3$, $M_5$, $M_7$, and $M_{13}$ as "composite"!** (For $p = 13$, $k = 315$ gives $q = 2(315)(13) + 1 = 8191 = M_{13}$!)

The fix is clean and airtight: never test any candidate $q > \sqrt{M_p}$ (for $p \le 256$, compute exact `max_q = math.isqrt((1 << p) - 1)`; for $p > 256$, stop if `q.bit_length() * 2 - 2 > p`). Here is our verified implementation in `code/prime_hunter.py`:

```python
def mersenne_trial_factor(p: int, k_limit: int = 50000) -> int | None:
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
        if q > 7 and (q % 3 == 0 or q % 5 == 0 or q % 7 == 0):
            continue
        if pow(2, p, q) == 1:
            return q
    return None
```

Look how fast that pre-filter works on famous composite Mersenne numbers:

- `mersenne_trial_factor(11)` $\to$ `23` (found on $k = 1$! $M_{11} = 2047 = 23 \times 89$)
- `mersenne_trial_factor(23)` $\to$ `47` (found on $k = 1$! $M_{23} = 8{,}388{,}607 = 47 \times 178{,}481$)
- `mersenne_trial_factor(37)` $\to$ `223` (found on $k = 3$! $M_{37} = 223 \times 616{,}318{,}177$)
- `mersenne_trial_factor(257)` $\to$ `None` within `k_limit = 50000` (indeed, $M_{257}$'s smallest prime factor is the 15-digit number `535006138814359`—which is why Marin Mersenne mistakenly thought $M_{257}$ was prime back in 1644!)

Notice also that checking `q % 3 == 0 or q % 5 == 0 or q % 7 == 0` skips composite $q$ candidates cheaply before paying for a modular exponentiation `pow(2, p, q)`. Even if a composite $q$ slipped past (say $q = 11 \times 13 = 143$), `pow(2, p, q) == 1` can only trigger if *every* prime factor of $q$ divides $2^p - 1$, in which case the smaller prime factor was already tested earlier in the loop!

> **Try It Yourself (4 mins):** Call `mersenne_trial_factor(p)` for the prime exponents $p \in \{11, 23, 29, 37, 41, 43, 47, 53, 59\}$ in Python. How many of those 9 composite Mersenne numbers get knocked out instantly with `k_limit = 2000`?

---

### 27. Building the Deterministic 64-Bit Miller-Rabin Engine

Now let's build the workhorse primality engine of **PrimeHunter**: a single helper `_miller_rabin_witness`, a **100% deterministic 64-bit** tester `is_prime_64(n)`, and an arbitrary-precision probable-prime tester `is_probable_prime(n, rounds=40)`.

```python
import secrets

MR_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

def _miller_rabin_witness(a: int, d: int, s: int, n: int) -> bool:
    """Return True if 'a' proves n is composite."""
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return False
    for _ in range(s - 1):
        x = (x * x) % n
        if x == n - 1:
            return False
    return True
```

Look closely at the bit-trick we use to write $n - 1 = d \cdot 2^s$ without a slow `while d % 2 == 0:` loop:

```python
d = n - 1
s = (d & -d).bit_length() - 1
d >>= s
```

Why does `(d & -d).bit_length() - 1` equal the number of trailing zero bits of $d$? In two's complement binary, `d & -d` isolates the **lowest set `1` bit** (for example, for $d = 560 = 1000110000_2$, `d & -d` is $16 = 10000_2$, whose `.bit_length()` is $5$, so $s = 5 - 1 = 4$, and `560 >> 4` gives $d = 35$!). That works in $O(1)$ C time even on 4,096-bit integers!

Now wrap `_miller_rabin_witness` in `is_prime_64(n)`:

```python
def is_prime_64(n: int) -> bool:
    if n < 2:
        return False
    for sp in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == sp:
            return True
        if n % sp == 0:
            return False
    if n >= (1 << 64):
        raise ValueError("is_prime_64 requires n < 2^64")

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
```

Pay attention to one critical guard line: **`a_mod = a % n; if a_mod == 0: continue`!** Why is that mandatory? Because Sinclair's bases include numbers like `325` and `1795265022` that can be *larger* than $n$ (or multiples of $n$ when $n$ itself is a prime factor of one of the bases, like $n = 13$ dividing $325 = 5^2 \times 13$!). If $a$ is a multiple of a prime $n$, then `pow(a, d, n)` returns `0`—which would falsely accuse prime $n$ of being composite if you didn't skip `a % n == 0`!

In our verification suite (`code/prime_hunter.py`), we cross-check `is_prime_64(n)` against `sieve_simple(100_000)` on every single integer from $0$ to $100{,}000$, verify it accepts $M_{61} = 2^{61} - 1 = 2{,}305{,}843{,}009{,}213{,}693{,}951$, and verify it catches every Carmichael number as well as the notorious 7-prime-base strong pseudoprime $341{,}550{,}071{,}728{,}321$.

For integers $\ge 2^{64}$, `is_probable_prime(n, rounds=40)` filters against the first 62 small primes (up to 293) and then draws 40 independent random bases via `secrets.randbelow(n - 3) + 2`—giving a worst-case composite false-positive rate under $2^{-80} < 10^{-24}$.

> **Try It Yourself (4 mins):** Test what happens if you remove `if a_mod == 0: continue` from `is_prime_64` and test $n = 5$ or $n = 13$ (or $n = 1795265022 / 2$ factors). Then test `is_prime_64` on the largest 64-bit unsigned prime, $2^{64} - 59 = 18{,}446{,}744{,}073{,}709{,}551{,}557$.

---

### 28. The Lucas-Lehmer Mersenne Hunter (Live to $M_{4423}$!)

Now we assemble all three stages into a live miniature GIMPS engine: `hunt_mersenne_primes(max_p=4423, tf_k_limit=2000)`.

```python
def hunt_mersenne_primes(max_p: int = 4423, tf_k_limit: int = 2000) -> dict[str, object]:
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

    return {
        "max_p": max_p,
        "prime_exponents": len(exponents),
        "tf_eliminated": tf_eliminated,
        "ll_tested": ll_tested,
        "mersenne_exponents": found,
        "elapsed_s": time.perf_counter() - t0,
    }
```

When we run `python3 code/prime_hunter.py`, watch what our pure-Python pipeline produces live:

```text
9. Running PrimeHunter Mersenne pipeline up to p = 4423...
   Prime exponents <= 4423: 602 | Trial-factor eliminated: 283 | Lucas-Lehmer tested: 318 | Found: 20 Mersenne primes in 2.73s
   Exponents: [2, 3, 5, 7, 13, 17, 19, 31, 61, 89, 107, 127, 521, 607, 1279, 2203, 2281, 3217, 4253, 4423]
```

Stop and savor that output for a second!

- In **2.73 seconds** of pure standard-library Python—zero C extensions, zero GPUs—your machine just rediscovered **all 20 Mersenne primes** that took humanity from Euclid (300 BCE) through Alexander Hurwitz's IBM 7090 mainframe in **November 1961** to discover!
- The 20th prime on that list, $M_{4423} = 2^{4423} - 1$, has **1,332 decimal digits**—more digits than a full printed page of text!
- Look at the funnel numbers: out of **601** odd prime exponents $\le 4423$, our tiny 2,000-step trial-factor pre-screener knocked out **283 composites (47.1%)** before Lucas-Lehmer even started, cutting total runtime nearly in half!

Notice how sparse Mersenne primes become as $p$ grows: there are 12 Mersenne primes below $p = 128$, then a massive desert of 394 integers before $M_{521}$, then 8 more up to $M_{4423}$, and only 32 more known between $4{,}423$ and $136{,}279{,}841$!

> **Try It Yourself (5 mins):** Bump `max_p` in `hunt_mersenne_primes` up to `9941` (the 21st and 22nd Mersenne primes are $M_{9689}$ and $M_{9941}$, each ~3,000 digits) or run `lucas_lehmer(9689)` directly and time how long Python's Karatsuba multiplication takes on a 2,917-digit prime!

---

### 29. Generating Cryptographic & Safe Primes Safely

Hunting giant Mersenne primes is for glory; generating random 256-bit to 2,048-bit primes is what keeps banking, SSH, and TLS alive every millisecond. Let's build both `generate_prime(bits)` (used for RSA factors $p, q$) and `generate_safe_prime(bits)` ($p = 2q + 1$, used for Diffie-Hellman and SRP groups).

#### Standard Cryptographic Primes

To generate a random $b$-bit prime safely: (1) always use `secrets.randbits(bits)`, **never** `random` (Mersenne Twister state can be cloned after 624 outputs); (2) force exact bit length and oddness via `secrets.randbits(bits) | (1 << (bits - 1)) | 1`; (3) pre-filter by small primes up to 293 (rejecting >84% of odd composites in nanoseconds); and (4) confirm with 40 rounds of Miller-Rabin.

#### Safe Primes ($p = 2q + 1$) & the Mod-12 Speedup

A **safe prime** $p = 2q + 1$ needs *both* $q$ and $p$ prime simultaneously (density $\sim O(1/b^2)$). By §11, any safe prime $p > 7$ requires $q \equiv 2 \pmod 3$ (otherwise $3 \mid q$ or $3 \mid (2q+1)$), hence $q \equiv 5 \pmod 6$ and $p \equiv 11 \pmod{12}$. Pairing that congruence with a small-prime filter and a fast 1-round screen on $q$ gives:

```python
def generate_safe_prime(bits: int, rounds: int = 40) -> tuple[int, int, int]:
    q_bits = bits - 1
    high_bit = 1 << (q_bits - 1)
    candidates = 0
    while True:
        candidates += 1
        q = secrets.randbits(q_bits) | high_bit | 1
        if q % 3 != 2:
            continue
        p = (q << 1) + 1
        if any(q % sp == 0 or p % sp == 0 for sp in SMALL_PRIMES if sp > 3):
            continue
        if not is_probable_prime(q, rounds=1):
            continue
        if not is_probable_prime(p, rounds=rounds):
            continue
        if is_probable_prime(q, rounds=rounds):
            return p, q, candidates
```

Look at our verified run in `code/prime_hunter.py`:

```text
10. Crypto primes: 256-bit prime in 5.4 ms (102 candidates); 256-bit safe prime in 196.3 ms (38951 candidates).
```

Wait—why did a 256-bit safe prime scan ~39,000 candidates while a regular 256-bit prime scanned only ~102? Exactly as PNT predicts! Roughly 1 in 89 odd 256-bit numbers is prime, whereas hitting *both* $q$ and $2q + 1$ prime simultaneously is roughly $89 \times 89 \approx 8{,}000$ to $40{,}000$ candidates (depending on luck and the small-prime correlation constant)—and our mod-3 and small-prime pre-filters chew through 39,000 candidates in **under 0.2 seconds**!

> [!WARNING]
> **Toy vs. Production Crypto:** `generate_prime()` and `generate_safe_prime()` teach the exact math behind OpenSSL and libsodium, and they are great for learning and testing. For real production TLS/SSH keys, always use audited libraries (OpenSSL, BoringSSL, libsodium, Python's `cryptography` package) that also enforce constant-time side-channel protections and minimum prime-gap checks $|p - q|$.

> **Try It Yourself (4 mins):** Call `generate_prime(1024)` five times in Python and average both the millisecond runtime and the number of candidates tested. Compare your average candidate count against the Prime Number Theorem prediction ($1024 \ln 2 / 2 \approx 355$ odd candidates!).

---

### 30. Benchmarking, Verification Harness & Comparing Against GIMPS Scale

Never trust a number-theory script until you put it under a ruthless verification harness. Our `run_verification()` function in `code/prime_hunter.py` asserts every single mathematical claim in this guide on every run—$\pi(10^k)$ counts, Euclid's $P_6+1 = 30031 = 59 \times 509$, Euler's $n^2+n+41$, five Carmichael numbers, Fermat's $F_0\dots F_5$, Cole's $M_{67}$, exact record digit counts, 64-bit Miller-Rabin vs. sieve agreement up to $100{,}000$, all 20 Mersenne primes up to $M_{4423}$, and cryptographic prime generation.

Here are the verified benchmark numbers measured on a single CPU core in pure Python 3 (`python3 code/prime_hunter.py`):

| Algorithm | Workload | Runtime (Pure Python 3) | Big-O Scaling |
|---|---|---:|---|
| Naive Trial Division | All primes $\le 10^5$ | `53.6 ms` | $O(N \sqrt{N} / \log N)$ |
| Deterministic 64-bit Miller-Rabin | All primes $\le 10^5$ | `62.8 ms` | $O(N \log^2 N)$ |
| Odd-Only Sieve of Eratosthenes | All primes $\le 10^6$ | `13.6 ms` | $O(N \log \log N)$ |
| Segmented L1-Cache Sieve | Count primes $\le 10^7$ | `36.4 ms` | $O(N \log \log N)$, $O(\sqrt{N})$ RAM |
| PrimeHunter Mersenne Pipeline | All 20 Mersenne primes $\le M_{4423}$ | `2.73 s` | $O(p \cdot p^{1.585})$ (Karatsuba) |
| Crypto Prime Generator | 256-bit prime (40-round MR) | `5.4 ms` | $O(b^3)$ |
| Safe Prime Generator | 256-bit safe prime ($p = 2q+1$) | `196.3 ms` | $O(b^4)$ |

Notice two eye-opening engineering lessons hiding in that table:

1. **Sieve vs. Miller-Rabin:** For testing *every* number from $1$ to $10^6$, a sieve (`13.6 ms` for $10^6$) crushes running Miller-Rabin one by one (`62.8 ms` for just $10^5$—nearly **50x slower**!). Conversely, for testing a *single* 256-bit number, a sieve is physically impossible while Miller-Rabin finishes in **0.05 milliseconds**! Pick the right weapon for the job.
2. **Python Karatsuba vs. GIMPS GPU IBDWT:** Our pure-Python Lucas-Lehmer took ~2.7 seconds total up to $p = 4{,}423$ (1,332 digits). How long would Python's $O(p^{2.585})$ Karatsuba Lucas-Lehmer take on $M_{136279841}$ (30,800x larger exponent)? Scaling $(30{,}800)^{2.585} \approx 4 \times 10^{11}$ times slower—roughly **30,000 years** on one CPU core! Switching from Python Karatsuba to C++/CUDA IBDWT FFT ($O(p^2 \log p)$ with AVX-512 / Tensor/FP64 GPU cores) collapses 30,000 years down to **~1–2 days** on a single NVIDIA H100 GPU!

That gap—from 30,000 years to 48 hours—is the raw power of algorithm engineering.

---

## Part 6: Primes in Cryptography, Frontier Mysteries & Troubleshooting

### 31. Primes Powering HTTPS, RSA & Real-World Cryptographic Failures

Every padlock icon in your web browser leans on prime numbers—either via **RSA** (still widely used in TLS certificates, code signing, and SSH keys) or **Diffie-Hellman / Elliptic Curve Cryptography** (which operates over finite fields $\mathbb{F}_p$ defined by carefully chosen primes like Curve25519's $p = 2^{255} - 19$!). For the full operational security picture, see *The "Pro Enough" Cybersecurity Primer*; here is the exact prime-number engine inside RSA.

#### How RSA Works (Worked Example)

1. **Key Generation (Alice):**

    - Pick two distinct secret primes, say $p = 61$ and $q = 53$ (in real life, each is 1,024 or 2,048 bits!).
    - Multiply them to form the **public modulus**: $n = p \cdot q = 61 \times 53 = 3{,}233$.
    - Compute Euler's totient: $\varphi(n) = (p - 1)(q - 1) = 60 \times 52 = 3{,}120$.
    - Choose a public exponent $e$ coprime to $\varphi(n)$ (real systems use $e = F_4 = 65537$; here let's use $e = 17$).
    - Compute the **private exponent** $d = e^{-1} \bmod \varphi(n)$ using the Extended Euclidean Algorithm (`pow(17, -1, 3120)` in Python): $d = 2{,}753$ (check: $17 \times 2753 = 46{,}801 = 15 \times 3120 + 1 \equiv 1 \pmod{3120}$!).
    - Publish $(n = 3233, e = 17)$; lock away $p, q, d$ forever!

2. **Encryption (Bob sends message $m = 65$):** Bob computes $c = m^e \bmod n = 65^{17} \bmod 3233 = 2790$.
3. **Decryption (Alice recovers $m$):** Alice computes $c^d \bmod n = 2790^{2753} \bmod 3233 = 65$.

```mermaid
sequenceDiagram
    participant Alice as Alice (Key Owner)
    participant Net as Public Internet
    participant Bob as Bob (Sender)

    Alice->>Alice: Generate secret primes p and q, compute n = p*q and d = e^-1 mod (p-1)(q-1)
    Alice->>Net: Publish Public Key (n, e)
    Net->>Bob: Deliver Public Key (n, e)
    Bob->>Bob: Encrypt ciphertext c = m^e mod n
    Bob->>Alice: Send c over insecure network
    Alice->>Alice: Decrypt m = c^d mod n (Euler's Theorem!)
```

Why does decryption recover $m$? By **Euler's Theorem** (the composite-modulus cousin of Fermat's Little Theorem), $m^{\varphi(n)} \equiv 1 \pmod n$, so $m^{ed} = m^{1 + k\varphi(n)} = m \cdot (m^{\varphi(n)})^k \equiv m \pmod n$! An attacker sees $(n, e, c)$, but without factoring $n$ back into $p$ and $q$, they cannot compute $\varphi(n)$ or $d$.

#### Three Real-World Disasters Caused by Bad Prime Generation

1. **2008 Debian OpenSSL Bug (CVE-2008-0166):** Commenting out two lines to silence a Valgrind warning stripped entropy down to the 15-bit PID (`32,768` possible seeds per key size), letting attackers precompute and break every affected SSH/TLS key in seconds.
2. **Shared Prime Factors ("Mining Your Ps and Qs", 2012):** Heninger et al. and Lenstra et al. ran fast **batch GCD** (`math.gcd(n1, n2)`) across millions of internet TLS/SSH keys from low-entropy embedded routers; whenever two moduli shared one prime $p$, $\gcd(p q_1, p q_2) = p$ broke both keys in microseconds.
3. **ROCA (2017):** Infineon smartcard chips generated structured primorial primes $p = k M + (65537^a \bmod M)$ for speed, enabling Coppersmith lattice factoring of 1024- and 2048-bit RSA keys.

Lesson: **cryptographic primes must be independently drawn from a seeded CSPRNG with zero algebraic shortcuts.**

> **Try It Yourself (4 mins):** Simulate the "Mining Your Ps and Qs" attack in Python! Pick three 64-bit primes $p, q_1, q_2$, compute $n_1 = p \cdot q_1$ and $n_2 = p \cdot q_2$, and watch `math.gcd(n1, n2)` recover $p$ instantaneously—then divide to recover both $q_1$ and $q_2$!

---

### 32. Factoring Big Numbers: From Pollard's Rho to Shor's Algorithm

Everything in RSA relies on an asymmetric cliff: **testing** whether a 300-digit integer is prime takes ~1 millisecond, while **factoring** a 600-digit product of two 300-digit primes is completely beyond every classical supercomputer on Earth. Why? And what algorithms actually try to scale that cliff?

#### Classical Factoring Ladder

1. **Trial Division — $O(\sqrt{n})$:** Good up to ~12–15 digits.
2. **Pollard's Rho (1975) — $O(n^{1/4})$:** Walks $x_{k+1} = (x_k^2 + c) \bmod n$ with tortoise-and-hare cycle detection and $\gcd(|x - y|, n)$, pulling out 15–25 digit factors (like $F_5$'s `641`) in milliseconds.
3. **Elliptic Curve Method (ECM, 1987):** Complexity depends on the *smallest* prime factor $p$, extracting 30–80 digit factors out of huge composites.
4. **Quadratic Sieve (QS, 1981):** Builds a congruence of squares $x^2 \equiv y^2 \pmod n$ so $\gcd(x - y, n)$ splits $n$; fastest classical method for 40–100 digit hard semiprimes.
5. **General Number Field Sieve (GNFS, 1990s):** Reigning classical champion above 100 digits, with sub-exponential complexity:

$$
L_n\!\left[\tfrac{1}{3},\, (64/9)^{1/3}\right] = \exp\!\left((1.923 + o(1))(\ln n)^{1/3}(\ln \ln n)^{2/3}\right).
$$

The public GNFS record is **RSA-250** (829 bits / 250 digits, factored in 2020 in ~2,700 core-years); 2,048-bit RSA remains completely out of classical reach.

#### The Quantum Wild Card: Shor's Algorithm (1994)

Peter Shor proved a fault-tolerant quantum computer can factor an $n$-bit integer in polynomial time $O((\log n)^3)$ (see *The "Pro Enough" Guide to Quantum Mechanics*): pick random $a$ coprime to $n$, use the **Quantum Fourier Transform (QFT)** to find the period $r$ where $a^r \equiv 1 \pmod n$, and whenever $r$ is even with $a^{r/2} \not\equiv -1 \pmod n$, compute $\gcd(a^{r/2} - 1, n)$ to extract a nontrivial factor—the exact same square-root-of-1 trick from Miller-Rabin (§15)! As of December 2026, quantum hardware is still far short of the millions of physical qubits needed to break RSA-2048, yet standards bodies are actively deploying **post-quantum cryptography** (NIST ML-KEM and ML-DSA) against "harvest now, decrypt later" threats.

> **Try It Yourself (5 mins):** Code a 12-line Pollard's rho function in Python (`f(x) = (x*x + 1) % n`, tortoise `x = f(x)`, hare `y = f(f(y))`, check `g = math.gcd(abs(x - y), n)`) and watch it factor Fermat's $F_5 = 4{,}294{,}967{,}297$ and $2^{31} + 1$ in less than a millisecond!

---

### 33. The Greatest Unsolved Mysteries of Prime Numbers

For all the 41-million-digit triumphs and cryptographic miracles we have built, prime numbers remain full of deceptively simple questions that a ten-year-old can understand and humanity's finest minds have battled for centuries.

#### 1. Goldbach's Conjecture (1742)
> *Every even integer greater than $2$ can be written as the sum of two primes.* ($4 = 2+2$, $6 = 3+3$, $8 = 3+5$, $100 = 3+97 = 11+89 = \dots$)

Verified computationally up to **$4 \times 10^{18}$**—not a single failure—and heuristics suggest the number of prime pairs adding to $2n$ actually *grows* as $2n$ gets larger! In 2013, Harald Helfgott proved the **Weak (Ternary) Goldbach Conjecture** (every odd integer $> 5$ is the sum of three primes), yet the original two-prime binary conjecture remains unproven.

#### 2. The Twin Prime Conjecture & the Bounded Gaps Breakthrough
> *Are there infinitely many prime pairs $(p, p+2)$?*

For 2,000 years, mathematicians couldn't even prove there exists *any* finite bound $H$—even $H = 1{,}000{,}000{,}000$—such that $p_{n+1} - p_n \le H$ happens infinitely often! Then came one of the greatest collaborative sprints in modern math:

- **April 2013 — Yitang Zhang:** Proved unconditionally that infinitely many prime pairs differ by at most **$70{,}000{,}000$**.
- **Summer 2013 — Polymath8a (Terence Tao et al.):** Sharpened Zhang's bound to **$4{,}680$**.
- **November 2013 — James Maynard (and independently Tao):** Introduced multidimensional sieve weights slashing the bound to **$600$** (contributing to Maynard's **2022 Fields Medal**).
- **2014 — Polymath8b:** Reached **$H \le 246$ unconditionally** (and **$H \le 6$** assuming the Generalized Elliott-Halberstam conjecture).

Why did the sprint stop at $246$ (and $6$) instead of $2$? Because of sieve theory's **parity barrier**: classical sieves cannot distinguish integers with an *odd* vs. *even* number of prime factors, so reaching Twin Primes ($H = 2$) requires tools beyond pure sieves.

![Prime gaps up to 1,000 plotted against average gap ln(p) alongside a log bar chart of the Bounded Prime Gaps milestones from Zhang 70M to Polymath8b 246 and Twin Primes 2](figures/fig07_prime_gaps_landscape.svg)

*Figure 7. Left: prime gaps $g_n = p_{n+1} - p_n$ up to $1{,}000$ oscillate wildly around the smooth average $\ln p$ (green dots mark twin primes; the widest gap below $1{,}000$ is $20$, from $887$ to $907$). Right: the dramatic collapse of proven bounded prime gaps from $70{,}000{,}000$ down to $246$.*

#### 3. Legendre's Conjecture
> *Is there always at least one prime strictly between $n^2$ and $(n + 1)^2$ for every positive integer $n$?*

It sounds almost trivially true—there are $2n$ integers between $n^2$ and $(n+1)^2$, while average prime spacing is only $\approx 2 \ln n \ll 2n$! Yet proving no freakishly wide prime desert ever swallows an entire $[n^2, (n+1)^2]$ interval remains completely open—even assuming the Riemann Hypothesis!

#### 4. The Riemann Hypothesis (and Its December 2026 Status)

In 1859, Bernhard Riemann extended Euler's zeta function to complex numbers $s = \sigma + it$:

$$
\zeta(s) = \sum_{n=1}^{\infty} \frac{1}{n^s} = \prod_{p\text{ prime}} \frac{1}{1 - p^{-s}} \qquad (\operatorname{Re}(s) > 1),
$$

and analytically continued $\zeta(s)$ across the entire complex plane (except a simple pole at $s = 1$). Every negative even integer ($-2, -4, -6, \dots$) is a "trivial zero." Every other zero—the **nontrivial zeros**—lives inside the critical strip $0 < \operatorname{Re}(s) < 1$.

> **The Riemann Hypothesis (RH):** Every nontrivial zero of $\zeta(s)$ lies strictly on the **critical line** $\operatorname{Re}(s) = \tfrac{1}{2}$.

Why do prime-number hunters care about zeros of a complex function? Because Riemann's **Explicit Formula** expresses the jagged error $\pi(x) - \operatorname{li}(x)$ as a symphony of waves—one harmonic wave for each nontrivial zero $\rho = \sigma + it$, with amplitude proportional to $x^\sigma$! If every zero has $\sigma = \tfrac{1}{2}$, all waves cancel cleanly and the Prime Number Theorem error is as small as square-root random-walk noise allows:

$$
\left|\pi(x) - \operatorname{li}(x)\right| = O\!\left(\sqrt{x} \log x\right).
$$

Conversely, if even *one* zero strayed off the line to $\sigma = 0.75$, prime counts would wobble wildly with amplitude $x^{0.75}$! Billions of trillions of zeros have been computed numerically (over $3 \times 10^{12}$ zeros checked by Platt and Trudgian)—every single one sitting squarely on $\operatorname{Re}(s) = \tfrac{1}{2}$.

> [!IMPORTANT]
> **December 2026 Status Update on the Riemann Hypothesis:** On **November 20, 2026**, mathematician **Levent Alpöge** announced an AI-assisted **Lean 4 formalization** of both the Riemann Hypothesis and the Generalized Riemann Hypothesis (GRH), whose compilation against standard mathematical axioms was independently verified by the **Lean Focused Research Organization (Lean FRO)** and the **Mathlib Initiative**. As of December 2026, human-readable mathematical exposition and peer scrutiny of the formalized definitions and theorem statements are underway. The **Clay Mathematics Institute's** rules require publication in a refereed journal followed by a two-year waiting period of general acceptance before any award, so the **\$1 million Millennium Prize** has **not** been awarded. It is a historic moment for both number theory and formal verification; stay tuned to primary announcements from the Clay Mathematics Institute and Lean FRO as peer review unfolds.

---

### 34. "My Prime Test Is Slow or Lying, Now What?" — Troubleshooting Playbook

When a prime script hangs, burns all your RAM, claims `561` is prime, or throws away `7` as composite, don't panic—almost every bug in prime-number programming falls into one of nine repeatable failure modes. Keep this diagnostic table right beside your terminal:

| Symptom | Likely Root Cause | Fast Diagnostic | Concrete Fix |
|---|---|---|---|
| Script claims `561`, `1105`, or `1729` is prime | Using a plain Fermat test (`pow(a, n-1, n) == 1`) instead of Miller-Rabin | Test `is_prime(561)` and `is_prime(1729)` | Switch to Miller-Rabin (`is_prime_64` / `is_probable_prime`) or Baillie-PSW |
| Deterministic Miller-Rabin fails on `341550071728321` | Used only first 7 *prime* bases `{2..17}` instead of Sinclair's 7 bases or all 12 primes up to `37` | Run `is_prime_64(341550071728321)` | Use Sinclair's 7 bases `(2, 325, 9375, 28178, 450775, 9780504, 1795265022)` |
| Miller-Rabin falsely rejects small primes like `5`, `13`, or `17` | Base $a$ is a multiple of $n$ (`a % n == 0`), giving `pow(a, d, n) == 0` | Check primes $\le 100$ against `sieve_simple(100)` | Add `a_mod = a % n; if a_mod == 0: continue` and small-prime pre-checks |
| `is_prime(n)` lies on huge perfect squares like $(10^8 + 7)^2$ | Used `int(n ** 0.5)` float root (loses precision above $2^{53}$) | Compare `int(n**0.5)**2` vs `n` | Always use exact `math.isqrt(n)`! |
| `pow` hangs forever or uses 100% RAM | Wrote `(a ** e) % n` instead of 3-argument `pow(a, e, n)` | Look for `**` before `%` | Always use `pow(a, e, n)` (modular binary exponentiation) |
| `ValueError: Exceeds the limit (4300 digits)` | Called `str()` or `print()` on a prime $> 4{,}300$ digits in Python 3.11+ | Check `n.bit_length()` before printing | Compute digits via `int(n.bit_length() * 0.30103) + 1` or call `sys.set_int_max_str_digits(0)` locally |
| Mersenne trial factorer rejects $M_3=7$, $M_5=31$, $M_{13}=8191$ | Candidate $q = 2kp + 1$ reached $M_p$ itself, so `pow(2, p, M_p) == 1` | Print the returned factor `q` alongside $M_p$ | Break the loop whenever $q > \sqrt{M_p}$ (`max_q = math.isqrt((1 << p) - 1)`) |
| `lucas_lehmer(p)` returns nonsense on composite $p$ | Forgot to check that exponent $p$ itself is prime (e.g., $p = 9$ or $p = 15$) | Check `is_prime_64(p)` first | Guard `lucas_lehmer(p)` with `if p == 2: return True; if not is_prime_64(p): return False` |
| Sieve gets 20x slower or OOMs past $10^8$ | Single giant array spills out of L1/L2 cache and RAM | Monitor RSS memory & segment size | Switch to `segmented_sieve` with 32 KB–64 KB `bytearray` segments |
| Generated RSA/DH keys fail security audit | Used `random.getrandbits` instead of `secrets.randbits`, or reused entropy | Inspect imports for `random` | Use `secrets.randbits`, force top & bottom bits, and prefer audited crypto libraries in production |

#### Five-Step Sanity Check for Any New Prime Function

Before you trust any custom prime routine you write, run this five-point gauntlet:

1. **Edge cases:** Check `-7, 0, 1, 2, 3, 4, 9, 25, 49`. Only `2` and `3` should return `True`.
2. **Sieve cross-check:** Compare your primality tester against `sieve_simple(100_000)` on all 100,001 integers—zero discrepancies allowed.
3. **Carmichael & strong pseudoprime trap:** Assert `False` on `341`, `561`, `1105`, `1729`, `2465`, `2821`, and `341550071728321`.
4. **Precision boundary:** Assert `False` on `(10**8 + 7) ** 2` (a 17-digit square above $2^{53}$) and `True` on $2^{61} - 1$ and $2^{64} - 59$.
5. **Known big primes:** Assert `True` on $M_{127}$ (39 digits) and $M_{521}$ (157 digits) and `False` on $M_{67}$ and $F_5 = 2^{32} + 1$.

If your code passes all five checks cleanly and runs fast, congratulations—you are officially **pro enough** at prime numbers.

> **Try It Yourself (5 mins):** Intentionally introduce one bug from the troubleshooting table (such as replacing `math.isqrt(n)` with `int(n ** 0.5)` or removing the `a_mod == 0` guard) in a scratch copy of `code/prime_hunter.py`, run the verification suite, and watch which exact assertion catches it!

---
## Appendix A: The "Pro Enough" Prime Numbers Cheat Sheet

### By Job: Which Algorithm Should You Reach For?

| Job | Best Tool / Algorithm | Complexity | Key Notes |
|---|---|---|---|
| All primes up to $10^7$ | Odd-only Sieve of Eratosthenes | $O(N \log \log N)$ | ~14 ms to $10^6$ in Python `bytearray` |
| All primes up to $10^{10}$ | Segmented Sieve (L1 cache, 32 KB) | $O(N \log \log N)$, $O(\sqrt{N})$ RAM | Add mod-30 wheel in C/Rust |
| Exact primality for $n < 2^{64}$ | 7-base Deterministic Miller-Rabin | $O(\log^2 n)$ | Sinclair bases: `(2, 325, 9375, 28178, 450775, 9780504, 1795265022)` |
| General huge prime ($n \ge 2^{64}$) | Baillie-PSW or 40-round Miller-Rabin | $\tilde{O}(k \log^2 n)$ | Error $\le 4^{-40} < 10^{-24}$ for 40 random bases |
| Mathematical proof (general $n$) | ECPP (Elliptic Curve Primality Proving) | $\tilde{O}(\log^4 n)$ | Produces compact verifiable certificate |
| Proth number $k \cdot 2^n + 1$ ($k < 2^n$) | Proth's Theorem | $O(\log^2 n)$ | Find $a$ with $a^{(N-1)/2} \equiv -1 \pmod N$ |
| Mersenne $M_p = 2^p - 1$ (proof) | Lucas-Lehmer Test | $O(p^2 \log p)$ w/ IBDWT | $S_0=4$, $S_{k+1}=(S_k^2-2)\bmod M_p$; prime iff $S_{p-2}=0$ |
| Mersenne $M_p$ (record hunt) | Base-3 Fermat PRP + Gerbicz + Pietrzak | $O(p^2 \log p)$ | 99% cheaper double-check; LL confirms PRP hits |
| Mersenne pre-screen | Trial Factoring ($q = 2kp + 1$) | $O(K \log p)$ | Require $q \equiv \pm 1 \pmod 8$ and $q \le \sqrt{M_p}$ |
| Small/medium factoring (< 25 digits) | Pollard's Rho + Brent/Floyd | $O(n^{1/4})$ | Finds factors of $F_5$ in < 1 ms |
| Hard RSA factoring (> 100 digits) | General Number Field Sieve (GNFS) | $L_n[1/3, 1.923]$ | Classical record: RSA-250 (2020) |
| Crypto / safe primes | `secrets.randbits` + small sieve + MR | $O(b^3)$ / $O(b^4)$ | Safe primes $p = 2q+1 > 7$ satisfy $p \equiv 11 \pmod{12}$ |

### Core Formulas & Identities

| Identity / Formula | Expression | Where Used |
|---|---|---|
| Prime Number Theorem | $\pi(x) \sim \dfrac{x}{\ln x} \sim \operatorname{li}(x)$ | Density, random prime search estimates |
| $n$-th prime estimate | $p_n \approx n(\ln n + \ln \ln n - 1)$ | Sizing sieves for first $n$ primes |
| Decimal digits of $2^p - 1$ | $\lfloor p \log_{10}(2) \rfloor + 1$ | Sizing Mersenne primes |
| Fermat's Little Theorem | $a^{p-1} \equiv 1 \pmod p$ ($p \nmid a$) | Modular tests, Pollard $p-1$ |
| Euler's Theorem | $a^{\varphi(n)} \equiv 1 \pmod n$ ($\gcd(a,n)=1$) | RSA decryption proof |
| Korselt's Criterion | Square-free composite $n$ with $(p-1)\mid(n-1)$ | Identifying Carmichael numbers |
| Divisor count | $d(\prod p_i^{e_i}) = \prod (e_i + 1)$ | FTA applications |
| RH error bound | $\|\pi(x) - \operatorname{li}(x)\| = O(\sqrt{x}\log x)$ | Tightest PNT error bound |

### Symbols & Greek Letters Used in This Guide

| Symbol | Name | Meaning in Prime Theory |
|---|---|---|
| $\pi(x)$ | Pi (prime-counting) | Count of primes $\le x$ (not $3.14159\dots$) |
| $\operatorname{li}(x)$ | Logarithmic integral | $\int_0^x dt/\ln t$; tight smooth estimate of $\pi(x)$ |
| $\varphi(n)$ | Euler's totient (phi) | Count of integers in $1\dots n$ coprime to $n$ |
| $\zeta(s)$ | Riemann zeta | $\sum_{n=1}^\infty n^{-s} = \prod_p (1 - p^{-s})^{-1}$ |
| $\gamma$ | Euler-Mascheroni | $\approx 0.57721$; appears in Mertens & Mersenne heuristics |
| $\equiv \pmod n$ | Congruence | Same remainder modulo $n$ |
| $a \mid b$ | Divides | $a$ divides $b$ evenly ($b \bmod a = 0$) |
| $M_p$ | Mersenne number | $2^p - 1$ |
| $F_k$ | Fermat number | $2^{2^k} + 1$ |
| $\tilde{O}(\cdot)$ | Soft-O notation | Big-O ignoring logarithmic factors |

---

## Appendix B: The "Pro Enough" Glossary

### A

- **AKS Primality Test (Agrawal-Kayal-Saxena):** The first unconditional, deterministic, polynomial-time primality algorithm ($\tilde{O}(\log^6 n)$), proving PRIMES is in complexity class P; historically landmark but too slow for practical use.

### B

- **Baillie-PSW Primality Test:** A fast composite primality test pairing a base-2 strong Miller-Rabin test with a strong Lucas probable prime test; zero counterexamples have been found since 1980.
- **Binary Exponentiation:** Computing $a^e \bmod n$ in $O(\log e)$ steps by squaring and multiplying according to the binary bits of $e$ (Python's `pow(a, e, n)`).
- **BOINC (Berkeley Open Infrastructure for Network Computing):** Open-source volunteer distributed computing middleware used by PrimeGrid.
- **$B$-Smooth Number:** An integer whose prime factors are all less than or equal to a bound $B$; exploited by Pollard's $p-1$, ECM, QS, and GNFS.

### C

- **Carmichael Number:** A composite integer $n$ satisfying $a^{n-1} \equiv 1 \pmod n$ for every $a$ coprime to $n$ (smallest: $561 = 3 \times 11 \times 17$); defeats plain Fermat tests completely.
- **Chebyshev's Bias:** The persistent tendency of primes of the form $4k + 3$ to outnumber primes of the form $4k + 1$ up to almost all cutoffs $x$, driven by prime squares being $\equiv 1 \pmod 4$.
- **Composite Number:** An integer $n > 1$ that has a nontrivial divisor ($n = ab$ with $1 < a, b < n$).
- **Cousin Primes:** Two primes differing by $4$, such as $(3, 7)$ or $(7, 11)$.
- **CSPRNG (Cryptographically Secure Pseudorandom Number Generator):** An OS-backed random generator (like Python's `secrets`) whose outputs cannot be predicted from prior outputs.

### D

- **Divisor Function $d(n)$:** The count of positive divisors of $n$, computed from prime exponents as $\prod (e_i + 1)$.

### E

- **ECM (Elliptic Curve Method):** Hendrik Lenstra's factoring algorithm using random elliptic curves to extract 25-to-80-digit prime factors based on the size of the smallest factor rather than $n$.
- **ECPP (Elliptic Curve Primality Proving):** Fast practical algorithm producing compact, independently verifiable mathematical certificates proving general large integers prime.
- **EFF Cooperative Computing Awards:** Cash prizes by the Electronic Frontier Foundation for the first 1M (\$50K, claimed), 10M (\$100K, claimed), 100M (\$150K, unclaimed), and 1B (\$250K, unclaimed) digit primes.
- **Euclid's Lemma:** If a prime $p$ divides a product $ab$, then $p$ divides $a$ or $p$ divides $b$; the engine behind unique prime factorization.
- **Euler's Totient Function $\varphi(n)$:** The count of positive integers $\le n$ coprime to $n$; for $n = pq$, $\varphi(n) = (p-1)(q-1)$.

### F

- **Fermat Number ($F_k$):** An integer of the form $2^{2^k} + 1$; only $F_0$ through $F_4 = 65537$ are known to be prime.
- **Fermat's Little Theorem (FLT):** For prime $p$ and $p \nmid a$, $a^{p-1} \equiv 1 \pmod p$.
- **FFT (Fast Fourier Transform):** An $O(N \log N)$ transform enabling fast multiplication of multi-million-digit integers via polynomial convolution.
- **Fundamental Theorem of Arithmetic (FTA):** Every integer $n > 1$ factors into primes uniquely up to factor order.

### G

- **Generalized Fermat Number (GFN):** An integer $b^{2^n} + 1$ with even base $b$; holds the Dec 2026 non-Mersenne prime record ($2524190^{2097152} + 1$, 13.4M digits).
- **Gerbicz Error Checking:** Robert Gerbicz's low-overhead (<0.2%) rolling invariant check for Fermat PRP squarings that detects hardware bit-flips and rolls back only minutes of work.
- **GIMPS (Great Internet Mersenne Prime Search):** Volunteer distributed computing project launched in 1996 by George Woltman that discovered the last 18 Mersenne prime records.
- **GNFS (General Number Field Sieve):** Fastest known classical factoring algorithm for hard semiprimes over ~100 digits.
- **Goldbach's Conjecture:** Famous open problem stating every even integer $> 2$ is the sum of two primes.
- **GpuOwl / PRPLL:** Open-source GPU clients by Mihai Preda running IBDWT Fermat PRP tests with Gerbicz checking and Pietrzak proofs; PRPLL discovered $M_{136279841}$.

### I

- **IBDWT (Irrational Base Discrete Weighted Transform):** Crandall and Fagin's 1994 weighted FFT algorithm that multiplies and reduces modulo $2^p - 1$ simultaneously without zero-padding.

### K

- **Karatsuba Multiplication:** Divide-and-conquer integer multiplication running in $O(n^{1.585})$ time, used natively by Python for medium-large integers.
- **Korselt's Criterion:** Necessary and sufficient characterization of Carmichael numbers: square-free composite $n$ where $(p-1) \mid (n-1)$ for every prime $p \mid n$.

### L

- **L1 Cache:** Tiny (32–128 KB), ultra-fast CPU core memory; keeping segmented sieve arrays inside L1 cache avoids slow RAM stalls.
- **Legendre's Conjecture:** Unsolved conjecture stating a prime always exists between $n^2$ and $(n+1)^2$.
- **Logarithmic Integral $\operatorname{li}(x)$:** Smooth integral $\int_0^x dt/\ln t$ approximating $\pi(x)$ far more accurately than $x/\ln x$.
- **Lucas-Lehmer Test (LLT):** Deterministic test proving $M_p = 2^p - 1$ (odd prime $p$) prime iff $S_{p-2} \equiv 0 \pmod{M_p}$ where $S_0=4$ and $S_{k+1} = S_k^2 - 2$.

### M

- **Mersenne Prime ($M_p$):** A prime of the form $2^p - 1$ (requires $p$ prime); 52 are known as of Dec 2026, topped by $M_{136279841}$ (41,024,320 digits).
- **Miller-Rabin Primality Test:** Fast strong probable primality test checking for nontrivial square roots of $1 \bmod n$; deterministic under $2^{64}$ with 7 Sinclair bases.
- **Mills's Constant:** Real constant $A \approx 1.30637788\dots$ such that $\lfloor A^{3^n} \rfloor$ is always prime (requires pre-knowing the primes to compute $A$).
- **Mlucas:** Open-source portable C implementation of Lucas-Lehmer and Fermat PRP (used by Serge Batalov to verify $M_{136279841}$).

### P

- **Parity Barrier:** Fundamental limitation in classical sieve theory preventing sieves alone from separating numbers with an odd vs. even number of prime factors.
- **Pietrzak Proof:** Compact cryptographic VDF proof allowing a second machine to verify a multi-day Fermat PRP run in ~0.5–1% of the original compute time.
- **Pocklington's Theorem:** Primality criterion proving $N$ prime when a factored portion $F > \sqrt{N}$ of $N - 1$ is known.
- **Pollard's $p - 1$ Method:** Factoring algorithm extracting prime factors $q$ when $q - 1$ is $B$-smooth.
- **Pollard's Rho Algorithm:** Birthday-paradox cycle-finding factoring method running in $O(n^{1/4})$ time.
- **Prime Counting Function $\pi(x)$:** Exact number of primes less than or equal to $x$.
- **Prime Gap ($g_n$):** Distance $p_{n+1} - p_n$ between consecutive primes.
- **Prime Number Theorem (PNT):** Theorem (Hadamard & de la Vallée Poussin, 1896) proving $\pi(x) \sim x/\ln x \sim \operatorname{li}(x)$.
- **Prime95 (mprime):** George Woltman's flagship assembly-tuned GIMPS client for x86 CPUs.
- **PrimeGrid:** BOINC volunteer project hunting non-Mersenne giants (Proth, Generalized Fermat, Twin, Cullen/Woodall primes).
- **Primorial ($P_k$ or $p\#$):** Product of the first $k$ primes (or all primes $\le p$).
- **Proth Prime:** A prime of the form $k \cdot 2^n + 1$ with odd $k < 2^n$, provable in one modular exponentiation via Proth's Theorem.
- **PRP (Probable Prime):** An integer passing a fast modular test (such as base-3 Fermat PRP or Miller-Rabin) without yet having a deterministic proof.

### Q

- **Quadratic Sieve (QS):** Sub-exponential factoring algorithm dominating classical factoring for ~40–100 digit semiprimes.

### R

- **Riemann Hypothesis (RH):** Conjecture that all nontrivial zeros of $\zeta(s)$ lie on $\operatorname{Re}(s) = 1/2$, implying $|\pi(x) - \operatorname{li}(x)| = O(\sqrt{x}\log x)$.
- **ROCA Vulnerability (2017):** Infineon smartcard flaw where structured primorial primes allowed practical lattice factoring of 1024- and 2048-bit RSA keys.
- **RSA:** Public-key cryptosystem whose security rests on the asymmetry between multiplying two large primes and factoring their product $n = pq$.

### S

- **Safe Prime:** A prime $p = 2q + 1$ where $q$ is also prime (Sophie Germain prime), protecting Diffie-Hellman groups from small-subgroup attacks.
- **Segmented Sieve:** Cache-friendly Sieve of Eratosthenes scanning $[2, N]$ in fixed memory windows ($O(\sqrt{N})$ RAM).
- **Sexy Primes:** Two primes differing by $6$, such as $(5, 11)$ or $(7, 13)$.
- **Shor's Algorithm:** Polynomial-time quantum factoring algorithm using the Quantum Fourier Transform to find modular periods.
- **Sieve of Eratosthenes:** Ancient $O(N \log \log N)$ algorithm finding all primes $\le N$ by marking multiples starting at $p^2$.
- **Sophie Germain Prime:** A prime $q$ such that $2q + 1$ is also prime.

### T

- **Trial Division:** Testing candidate divisors up to $\sqrt{n}$; exact but $O(\sqrt{n})$ slow beyond ~15 digits.
- **Twin Primes:** Two primes differing by $2$, such as $(11, 13)$ or $(29, 31)$.

### U

- **Ulam Spiral:** Square spiral of integers revealing bright prime-rich diagonals governed by quadratic polynomials $4n^2 + bn + c$.
- **Unit:** An integer with a multiplicative inverse in $\mathbb{Z}$ ($1$ and $-1$); excluded from primes so factorization stays unique.

### W

- **Wheel Factorization:** Skipping multiples of the first few primes (e.g., mod-30 or mod-210 wheel) to eliminate 73–77% of sieve candidates upfront.

---

## Appendix C: Where to Learn More

### Classic & Practical Books

- **Richard Crandall & Carl Pomerance, *Prime Numbers: A Computational Perspective* (Springer, 2nd ed.):** The definitive engineer's and mathematician's bible on sieves, Miller-Rabin, ECPP, IBDWT FFT multiplication, ECM, and GNFS.
- **G. H. Hardy & E. M. Wright, *An Introduction to the Theory of Numbers* (Oxford, 6th ed.):** The timeless classic for clean proofs of Euclid's theorem, Fermat's Little Theorem, quadratic reciprocity, and elementary PNT.
- **Paulo Ribenboim, *The Little Book of Bigger Primes* (Springer):** A joyful, readable encyclopedia of prime records, special families, pseudoprimes, and open conjectures.
- **John Derbyshire, *Prime Obsession* (Joseph Henry Press):** One of the clearest popular-math walks through the Riemann Hypothesis, alternating readable history chapters with accessible math chapters.

### Live Prime Records, Databases & Volunteer Hunting

- **GIMPS (`mersenne.org`):** Official home of the Great Internet Mersenne Prime Search—live exponent status, Prime95/Mlucas/PRPLL downloads, and discovery announcements.
- **The PrimePages (`t5k.org`):** Founded by Chris Caldwell; the authoritative ranked database of the 5,000 largest known primes across Mersenne, Proth, Generalized Fermat, and Twin families.
- **PrimeGrid (`primegrid.com`):** BOINC-based volunteer computing community hunting record non-Mersenne primes.
- **OEIS (`oeis.org`):** The On-Line Encyclopedia of Integer Sequences—look up `A000040` (primes), `A000043` (Mersenne exponents), or `A002997` (Carmichael numbers).

### Software Tools & Video Channels

- **Software:** **SymPy** (`sympy.org`), **gmpy2** (Python bindings to GMP), **PARI/GP** (`pari.math.u-bordeaux.fr`), and Kim Walisch's blazingly fast C++ **primesieve** (`primesieve.org`).
- **3Blue1Brown (YouTube):** Visual masterpieces on the Riemann zeta function, analytic continuation, and Dirichlet's theorem.
- **Numberphile (YouTube):** Engaging interviews with James Maynard, Matt Parker, and prime hunters covering bounded prime gaps, Mersenne records, and Ulam spirals.

---

## Appendix D: Answers to the Try It Yourself Problems

- **§2:** Prime: `2`, `97`. Composite: `51` ($3 \times 17$), `57` ($3 \times 19$), `91` ($7 \times 13$). Neither: `-5` (negative), `0`, `1` (unit).
- **§3:** $2520 = 2^3 \cdot 3^2 \cdot 5 \cdot 7$ has $(3+1)(2+1)(1+1)(1+1) = 48$ positive divisors; $1{,}000{,}000 = 2^6 \cdot 5^6$ has $7 \times 7 = 49$ divisors. $\gcd(360, 2520) = 2^3 \cdot 3^2 \cdot 5 = 360$; $\operatorname{lcm}(360, 2520) = 2^3 \cdot 3^2 \cdot 5 \cdot 7 = 2520$.
- **§4:** $P_k + 1$ is **prime** for $k = 1..5$ ($3, 7, 31, 211, 2311$) and **composite** for $k = 6..10$, with smallest prime factors: $k=6 \to 59$, $k=7 \to 19$, $k=8 \to 347$, $k=9 \to 317$, $k=10 \to 331$.
- **§5:** $299 = 13 \times 23$ (composite, caught at $13 < \sqrt{299} \approx 17.3$); $317$ is **prime** (no prime $\le 17$ divides it). `10**13 + 37` takes ~100x longer than `1_000_000_007` because $\sqrt{10^{13}} / \sqrt{10^9} = 100$.
- **§6:** $M_{82589933} \to 24{,}862{,}048$ digits; $M_{136279841} \to 41{,}024{,}320$ digits; $2524190^{2097152} + 1 \to 13{,}426{,}224$ digits.
- **§7:** Pass $p = 5$ on $1\dots 50$ newly crosses out **only `25` and `35`** (all other multiples of 5 up to 50 are already divisible by 2 or 3). The 10,000th prime (`primes[9999]`) is **`104,729`**.
- **§8:** Primes $31..67$ mod 30: `31→1, 37→7, 41→11, 43→13, 47→17, 53→23, 59→29, 61→1, 67→7`—all in the 8 spokes! Mod-210 wheel survival fraction: $\varphi(210)/210 = (1 \cdot 2 \cdot 4 \cdot 6)/210 = 48/210 = 8/35 \approx 22.86\%$.
- **§9:** Expected 256-bit odd candidates: $(256 \ln 2) / 2 \approx \mathbf{88.7}$. Estimate for $p_{100{,}000}$: $10^5(\ln 10^5 + \ln\ln 10^5 - 1) \approx \mathbf{1{,}295{,}640}$ (within $0.31\%$ of exact `1,299,709`).
- **§10:** Team $4k + 1$ takes its very first lead at **$p = 26{,}861$** (1,473 primes of form $4k+1$ vs. 1,472 of form $4k+3$).
- **§11:** `641 * 6700417 == 4294967297 == 2**32 + 1`. For $q > 3$ prime, $q \not\equiv 0 \pmod 3$; if $q \equiv 1 \pmod 3$, then $p = 2q + 1 \equiv 3 \equiv 0 \pmod 3$ (composite!). Thus $q \equiv 2 \pmod 3$ and $q$ odd $\implies q \equiv 5 \pmod 6 \implies p = 2q + 1 \equiv 11 \pmod{12}$.
- **§12:** **86** of the first 100 values ($n = 0..99$) of $n^2 + n + 41$ are prime!
- **§13:** $2^{10} \bmod 11 = 1$ (matches Fermat's Little Theorem); $5^{11} \bmod 13$: $5^2\equiv 12\equiv -1$, $5^4\equiv 1$, $5^8\equiv 1$, so $5^{11} = 5^8 \cdot 5^2 \cdot 5 \equiv 1 \cdot (-1) \cdot 5 = -5 \equiv \mathbf{8} \pmod{13}$.
- **§14:** $1728 / 6 = 288$, $1728 / 12 = 144$, $1728 / 18 = 96$ (all exact integers, satisfying Korselt's Criterion). Every base coprime to 561 returns `1`.
- **§15:** $x_0 = 2^{85} \bmod 341 = 32$ (not $1$ or $340$); $x_1 = 32^2 \bmod 341 = 1024 \bmod 341 = 1$ without hitting $340$ first—so base $2$ is a Miller-Rabin witness proving $341$ is composite!
- **§17:** For $N = 193$, $(N-1)/2 = 96$: `pow(2, 96, 193) == 1`, `pow(3, 96, 193) == 1`, and **`pow(5, 96, 193) == 192 == -1 (mod 193)`**, proving $193$ prime with witness $a = 5$! (For $81$, no $a$ yields $80$.)
- **§19:** Since $21 = 3 \times 7$, $M_{21} = 2^{21} - 1$ is divisible by both $M_3 = 7$ and $M_7 = 127$. Complete factorization: $2{,}097{,}151 = 7^2 \times 127 \times 337$.
- **§20:** Using `(sq & 127) + (sq >> 7)` gives $S_0=4, S_1=14, S_2=67, S_3=42, S_4=111, S_5=0$. Passing composite $p = 9$ into raw Lucas-Lehmer without the prime-exponent guard gives $S_7 = 205 \neq 0$ (though in general you must still reject composite $p$ upfront because Lucas-Lehmer's theorem assumes $p$ is prime).
- **§22:** For $p = 23$, $k = 1$ gives $q = 2(1)(23) + 1 = 47$, and $47 \equiv 7 \pmod 8$ (valid!). Checking `pow(2, 23, 47)` immediately returns `1`—so **$47$** divides $M_{23} = 47 \times 178{,}481$!
- **§24:** Threshold $(10^8 - 1)/\log_{10}(2) \approx 332{,}192{,}806.2 \implies$ smallest prime exponent is **$p = 332{,}192{,}831$** (100,000,007 digits). Threshold $(10^9 - 1)/\log_{10}(2) \approx 3{,}321{,}928{,}091.6 \implies$ smallest prime exponent is **$p = 3{,}321{,}928{,}097$** (1,000,000,001 digits).
- **§25:** Very small segments (`1024`) pay extra Python outer-loop overhead; `32768`–`65536` hits the L1/L2 cache sweet spot; huge segments (`524288`+) spill out of L1 cache and slow down as `limit` reaches $10^7$–$10^8$.
- **§26:** **All 9** composite exponents are eliminated instantly within `k_limit = 2000`: $11 \to 23$, $23 \to 47$, $29 \to 233$, $37 \to 223$, $41 \to 13367$, $43 \to 431$, $47 \to 2351$, $53 \to 6361$, $59 \to 179951$.
- **§27:** Without `if a_mod == 0: continue`, primes dividing Sinclair's bases (like `5`, `13`, `37`) return `pow(0, d, n) == 0` and are falsely rejected! With the guard intact, `is_prime_64((1 << 64) - 59)` returns `True`.
- **§28:** `lucas_lehmer(9689)` returns `True` (a 2,917-digit prime!), typically completing in ~1–2 seconds in pure Python.
- **§29:** Over 5 trials, `generate_prime(1024)` typically averages ~200–450 odd candidates (matching PNT's ~355 mean, with high variance because geometric waiting times have standard deviation equal to their mean) and finishes in ~50–150 ms per prime.
- **§31:** `math.gcd(n1, n2)` returns `p` instantly (microseconds), and `n1 // p`, `n2 // p` immediately recover both secret partners `q1` and `q2`.
- **§32:** Pollard's rho factors $F_5 = 4{,}294{,}967{,}297 = 641 \times 6{,}700{,}417$ and $2^{31} + 1 = 2{,}147{,}483{,}649 = 3 \times 715{,}827{,}883$ in under a millisecond!
- **§34:** Removing `a_mod == 0` fails Assertion 8 (sieve vs. `is_prime_64` cross-check); replacing `math.isqrt` with `int(n ** 0.5)` breaks on large perfect squares above $2^{53}$ like `(10**8 + 7)**2`.
