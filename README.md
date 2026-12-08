# PrimeNumbersPE — The "Pro Enough" Guide to Prime Numbers: From Euclid to the Hunt for Giant Primes

A friendly, zero-gatekeeping, deeply practical guide to prime numbers—from Euclid's proof and cache-friendly sieves to deterministic Miller-Rabin, Lucas-Lehmer, IBDWT FFT multiplication, GIMPS cloud GPUs, cryptographic prime generation, and the Riemann Hypothesis.

## Files in This Repository

- **[`pro-enough-prime-numbers-guide.md`](pro-enough-prime-numbers-guide.md)** — Full Markdown source (34 sections across 6 parts, 4 appendices, 7 custom SVG figures, 7 Mermaid diagrams, and 27 hands-on exercises with worked answers).
- **[`pro-enough-prime-numbers-guide.html`](pro-enough-prime-numbers-guide.html)** — Standalone, offline, print-ready HTML handout (all SVG figures and diagrams inlined).
- **[`pro-enough-prime-numbers-guide.pdf`](pro-enough-prime-numbers-guide.pdf)** — Ready-to-share Letter-size PDF version.
- **[`figures/`](figures/)** — 7 custom vector SVG illustrations plus [`make_figures.py`](figures/make_figures.py) (pure Python 3 stdlib) to regenerate them.
- **[`code/`](code/)** — Complete, verified pure-Python 3 toolkit for the **PrimeHunter** running project ([`prime_hunter.py`](code/prime_hunter.py)).

## What's Inside

1. **Part 1: The Atoms of Arithmetic (§1–§6)** — Why primes matter (90-second history from Ishango and Euclid to cloud GPUs), why $1$ is excluded, the Fundamental Theorem of Arithmetic, Euclid's and Euler's proofs of infinitely many primes, trial division & the $\sqrt{n}$ ceiling, and setting up a zero-dependency Python 3 prime lab.
2. **Part 2: Sieves, Patterns & Prime Distribution (§7–§12)** — Sieve of Eratosthenes ($O(N \log \log N)$), wheel factorization & L1-cache segmented sieves, the Prime Counting Function $\pi(x)$ and Prime Number Theorem ($x/\ln x$ vs. $\operatorname{li}(x)$), prime gaps, Chebyshev's bias, the Ulam spiral, special prime families (Mersenne, Fermat, Generalized Fermat, Proth, Sophie Germain, Safe, Twin, Cousin, Sexy), and why no non-constant polynomial generates only primes.
3. **Part 3: Testing Primality — From Fermat to AKS (§13–§18)** — Modular arithmetic & binary exponentiation, Fermat's Little Theorem & the Carmichael number trap ($561 = 3 \times 11 \times 17$), Miller-Rabin & deterministic 64-bit base sets, Baillie-PSW, primality certificates (Pratt, Pocklington, Proth, ECPP), and the AKS primality test (theory vs. practice).
4. **Part 4: How Modern Mathematicians Hunt Giant Primes (§19–§24)** — Why Mersenne numbers $2^p - 1$ dominate the records, the Lucas-Lehmer test, multiplying 41-million-digit numbers with FFT & Crandall-Fagin IBDWT, the GIMPS multi-stage funnel (Trial Factoring, Pollard $p-1$, ECM), Fermat PRP with Gerbicz error checking & Pietrzak proofs, and the cloud-GPU era ($M_{136279841}$, PrimeGrid's 13.4M-digit Generalized Fermat prime, EFF prizes, and joining safely).
5. **Part 5: Running Project — Building "PrimeHunter" in Python (§25–§30)** — Step-by-step verified Python 3 build: L1-cache segmented sieve, Mersenne trial-factor pre-screener, deterministic 64-bit Miller-Rabin engine, Lucas-Lehmer hunter finding all 20 Mersenne primes up to $M_{4423}$ in under 3 seconds, cryptographic & safe prime generator, and verification/benchmark harness.
6. **Part 6: Primes in Cryptography, Frontier Mysteries & Troubleshooting (§31–§34)** — Primes in HTTPS/RSA/Diffie-Hellman (plus real-world Debian OpenSSL, shared-factor batch GCD, and ROCA failures), factoring from Pollard's rho and GNFS to Shor's quantum algorithm, Goldbach, Twin Primes (Zhang–Maynard–Polymath8b), Legendre, and the Riemann Hypothesis (with December 2026 Lean 4 status), plus a symptom-to-action **"My Prime Test Is Slow or Lying, Now What?"** playbook.
7. **Appendices A–D** — Prime Numbers Cheat Sheet & Greek Symbols Table, strictly alphabetical A–Z Glossary, Where to Learn More, and Verified Answers to all 27 Try It Yourself Exercises.

## Build

Regenerate the SVG figures, run the PrimeHunter verification suite, and build the standalone HTML and PDF using the Pro Enough guides kit:

```bash
python3 figures/make_figures.py
python3 code/prime_hunter.py
~/Claude/pe-guides-kit/.venv/bin/python ~/Claude/pe-guides-kit/build_guide.py pro-enough-prime-numbers-guide.md
```

## Read It Online

The latest edition of this guide, and the rest of the series, is free at **[proenough.com/guides](https://proenough.com/guides/)**.

## Suggest a Change

Corrections and improvements are welcome. [Open an issue](../../issues/new/choose) to flag a mistake, or send a pull request that edits `pro-enough-prime-numbers-guide.md` (the HTML and PDF are rebuilt after merging). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for the details.

## License

© 2026 Sam Posten, ProEnough LLC. Licensed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) (see [`LICENSE`](LICENSE)). You're free to read, print, share, and adapt it, including for classes and workshops, as long as you credit "Sam Posten, ProEnough LLC (proenough.com)" and share adapted versions under the same license.
