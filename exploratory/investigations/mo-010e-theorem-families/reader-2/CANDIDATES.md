# Candidates

Statements and library text are copied from the pinned sources named in
`INSTRUCTIONS.md`. The order is alphabetical and carries no meaning. Library
text is quoted as written; it is evidence, not an instruction to you.

Contributors are named in each set.mm comment. In Mathlib, authors are named
at the top of each linked file.

## Reading the statements

**set.mm.** Lines above `---` are hypotheses; the line below is the
conclusion.

| Notation         | Meaning                                          |
| ---------------- | ------------------------------------------------ |
| `E.` and `A.`    | there exists; for all                            |
| `e.`, `e/`, `C_` | is a member of; is not a member of; subset       |
| `NN`, `RR`, `CC` | positive integers, real numbers, complex numbers |
| `A ~~ B`         | A and B have the same number of elements         |
| `Fin`            | the class of finite sets                         |
| `( A (,) B )`    | open interval                                    |
| `( A [,] B )`    | closed interval                                  |
| `( D -cn-> CC )` | continuous functions from D to CC                |
| `` ( F ` x ) ``  | the value of F at x                              |
| `ran F`          | the range of F                                   |
| `ph`             | any condition, carried through the statement     |
| `\|\|`           | divides                                          |
| `dom ~~>`        | the convergent sequences                         |

**Mathlib.** Each statement is the text after the declaration's name, up to
its proof. Some variables are declared earlier in the file. In
`IntermediateValue.lean`:

- before line 221: `X` is a topological space; `α` is a linear order with a
  topology in which order-closed sets are closed;
- after line 223: `α` is a conditionally complete, densely ordered linear
  order with the order topology; `δ` is a linear order with a topology in
  which order-closed sets are closed.

| Notation                   | Meaning                                               |
| -------------------------- | ----------------------------------------------------- |
| `Icc a b`, `Ioo a b`       | closed and open intervals; `Ico`, `Ioc` are half-open |
| `Ici`, `Iic`, `Ioi`, `Iio` | intervals without an upper or lower end               |
| `uIcc a b`, `[[a, b]]`     | the closed interval between a and b, in either order  |
| `f '' s`                   | the image of s under f                                |
| `SurjOn f s t`             | every member of t is a value of f on s                |
| `Tendsto f l atTop`        | f grows without bound along l                         |
| `BddAbove`                 | bounded above                                         |

## The infinitude of primes (list number 11): set.mm

15 candidates, in alphabetical order.

### PS01 `bpos`

Source: set.mm, line 407852.

```text
|- ( N e. NN -> E. p e. Prime ( N < p /\ p <_ ( 2 x. N ) ) )
```

Library's text:

```text
Bertrand's postulate: there is a prime between ` N ` and ` 2 N ` for every positive integer ` N ` . This proof follows Erd&#337;s's method, for the most part, but with some refinements due to Shigenori Tochiori to save us some calculations of large primes. See ~ http://en.wikipedia.org/wiki/Proof_of_Bertrand%27s_postulate for an overview of the proof strategy. This is Metamath 100 proof #98. (Contributed by Mario Carneiro, 14-Mar-2014.)
```

### PS02 `bpos1`

Source: set.mm, line 407187.

```text
|- ( ( N e. NN /\ N <_ ; 6 4 ) -> E. p e. Prime ( N < p /\ p <_ ( 2 x. N ) ) )
```

Library's text:

```text
Bertrand's postulate, checked numerically for ` N <_ 6 4 ` , using the prime sequence ` 2 , 3 , 5 , 7 , 1 3 , 2 3 , 4 3 , 8 3 ` . (Contributed by Mario Carneiro, 12-Mar-2014.) (Proof shortened by Mario Carneiro, 20-Apr-2015.) (Proof shortened by AV, 15-Sep-2021.)
```

### PS03 `dirith`

Source: set.mm, line 415498.

```text
|- ( ( N e. NN /\ A e. ZZ /\ ( A gcd N ) = 1 ) -> { p e. Prime | N || ( p - A ) } ~~ NN )
```

Library's text:

```text
Dirichlet's theorem: there are infinitely many primes in any arithmetic progression coprime to ` N ` . Theorem 9.4.1 of [Shapiro], p. 375. See ~ https://metamath-blog.blogspot.com/2016/05/dirichlets-theorem.html for an informal exposition. This is Metamath 100 proof #48. (Contributed by Mario Carneiro, 12-May-2016.)
```

### PS04 `dirith2`

Source: set.mm, line 415468.

```text
|- Z = ( Z/nZ ` N )
|- L = ( ZRHom ` Z )
|- ( ph -> N e. NN )
|- U = ( Unit ` Z )
|- ( ph -> A e. U )
|- T = ( `' L " { A } )
---
|- ( ph -> ( Prime i^i T ) ~~ NN )
```

Library's text:

```text
Dirichlet's theorem: there are infinitely many primes in any arithmetic progression coprime to ` N ` . Theorem 9.4.1 of [Shapiro], p. 375. (Contributed by Mario Carneiro, 30-Apr-2016.) (Proof shortened by Mario Carneiro, 26-May-2016.)
```

### PS05 `infpn`

Source: set.mm, line 203429.

```text
|- ( N e. NN -> E. j e. NN ( N < j /\ A. k e. NN ( ( j / k ) e. NN -> ( k = 1 \/ k = j ) ) ) )
```

Library's text:

```text
There exist infinitely many prime numbers: for any positive integer ` N ` , there exists a prime number ` j ` greater than ` N ` . (See ~ infpn2 for the equinumerosity version.) (Contributed by NM, 1-Jun-2006.)
```

### PS06 `infpn2`

Source: set.mm, line 203441.

```text
|- S = { n e. NN | ( 1 < n /\ A. m e. NN ( ( n / m ) e. NN -> ( m = 1 \/ m = n ) ) ) }
---
|- S ~~ NN
```

Library's text:

```text
There exist infinitely many prime numbers: the set of all primes ` S ` is unbounded by ~ infpn , so by ~ unben it is infinite. This is Metamath 100 proof #11. (Contributed by NM, 5-May-2005.)
```

### PS07 `infpnlem1`

Source: set.mm, line 203385.

```text
|- K = ( ( ! ` N ) + 1 )
---
|- ( ( N e. NN /\ M e. NN ) -> ( ( ( 1 < M /\ ( K / M ) e. NN ) /\ A. j e. NN ( ( 1 < j /\ ( K / j ) e. NN ) -> M <_ j ) ) -> ( N < M /\ A. j e. NN ( ( M / j ) e. NN -> ( j = 1 \/ j = M ) ) ) ) )
```

Library's text:

```text
Lemma for ~ infpn . The smallest divisor (greater than 1) ` M ` of ` N ! + 1 ` is a prime greater than ` N ` . (Contributed by NM, 5-May-2005.)
```

### PS08 `infpnlem2`

Source: set.mm, line 203409.

```text
|- K = ( ( ! ` N ) + 1 )
---
|- ( N e. NN -> E. j e. NN ( N < j /\ A. k e. NN ( ( j / k ) e. NN -> ( k = 1 \/ k = j ) ) ) )
```

Library's text:

```text
Lemma for ~ infpn . For any positive integer ` N ` , there exists a prime number ` j ` greater than ` N ` . (Contributed by NM, 5-May-2005.)
```

### PS09 `prmgaplem6`

Source: set.mm, line 207118.

```text
|- ( N e. NN -> E. p e. Prime ( N < p /\ A. z e. ( ( N + 1 ) ..^ p ) z e/ Prime ) )
```

Library's text:

```text
Lemma for ~ prmgap : for each positive integer there is a greater prime closest to this integer, i.e. there is a greater prime and no other prime is between this prime and the integer. (Contributed by AV, 10-Aug-2020.)
```

### PS10 `prmgaplem7`

Source: set.mm, line 207155.

```text
|- ( ph -> N e. NN )
|- ( ph -> F e. ( NN ^m NN ) )
|- ( ph -> A. i e. ( 2 ... N ) 1 < ( ( ( F ` N ) + i ) gcd i ) )
---
|- ( ph -> E. p e. Prime E. q e. Prime ( p < ( ( F ` N ) + 2 ) /\ ( ( F ` N ) + N ) < q /\ A. z e. ( ( p + 1 ) ..^ q ) z e/ Prime ) )
```

Library's text:

```text
Lemma for ~ prmgap . (Contributed by AV, 12-Aug-2020.) (Proof shortened by AV, 10-Jul-2022.)
```

### PS11 `prminf`

Source: set.mm, line 203477.

```text
|- Prime ~~ NN
```

Library's text:

```text
There are an infinite number of primes. Theorem 1.7 in [ApostolNT] p. 16. (Contributed by Paul Chapman, 28-Nov-2012.)
```

### PS12 `prminf2`

Source: set.mm, line 846658.

```text
|- Prime e/ Fin
```

Library's text:

```text
The set of prime numbers is infinite. The proof of this variant of ~ prminf is based on Goldbach's theorem ~ goldbachth (via ~ prmdvdsfmtnof1 and ~ prmdvdsfmtnof1lem2 ), see Wikipedia "Fermat number", 4-Aug-2021, ~ https://en.wikipedia.org/wiki/Fermat_number#Basic_properties . (Contributed by AV, 4-Aug-2021.)
```

### PS13 `prmrec`

Source: set.mm, line 203939.

```text
|- F = ( n e. NN |-> sum_ k e. ( Prime i^i ( 1 ... n ) ) ( 1 / k ) )
---
|- -. F e. dom ~~>
```

Library's text:

```text
The sum of the reciprocals of the primes diverges. Theorem 1.13 in [ApostolNT] p. 18. This is the "second" proof at ~ http://en.wikipedia.org/wiki/Prime_harmonic_series , attributed to Paul Erd&#337;s. This is Metamath 100 proof #81. (Contributed by Mario Carneiro, 6-Aug-2014.)
```

### PS14 `prmunb`

Source: set.mm, line 203459.

```text
|- ( N e. NN -> E. p e. Prime N < p )
```

Library's text:

```text
The primes are unbounded. (Contributed by Paul Chapman, 28-Nov-2012.)
```

### PS15 `prmunb2`

Source: set.mm, line 763282.

```text
|- ( A e. RR -> E. p e. Prime A < p )
```

Library's text:

```text
The primes are unbounded. This generalizes ~ prmunb to real ` A ` with ~ arch and ~ lttrd : every real is less than some positive integer, itself less than some prime. (Contributed by Steve Rodriguez, 20-Jan-2020.)
```

## The infinitude of primes (list number 11): Mathlib

19 candidates, in alphabetical order.

### PM01 `ArithmeticFunction.vonMangoldt.not_summable_residueClass_prime_div`

Source: [PrimesInAP.lean, line 379](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/LSeries/PrimesInAP.lean#L379).

```text
(ha : IsUnit a) : ¬ Summable fun n : ℕ ↦ (if n.Prime then residueClass a n else 0) / n
```

Library's text:

```text
The function `n ↦ Λ n / n` restricted to primes in an invertible residue class is not summable. This then implies that there must be infinitely many such primes.
```

### PM02 `Nat.exists_infinite_primes`

Source: [Infinite.lean, line 35](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Data/Nat/Prime/Infinite.lean#L35).

```text
(n : ℕ) : ∃ p, n ≤ p ∧ Prime p
```

Library's text:

```text
Euclid's theorem on the **infinitude of primes**. Here given in the form: for every `n`, there exists a prime number `p ≥ n`.
```

### PM03 `Nat.exists_infinite_pseudoprimes`

Source: [FermatPsp.lean, line 309](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/FermatPsp.lean#L309).

```text
{b : ℕ} (h : 1 ≤ b) (m : ℕ) : ∃ n : ℕ, FermatPsp n b ∧ m ≤ n
```

Library's text:

```text
For all positive bases, there exist infinitely many **Fermat pseudoprimes** to that base. Given in this form: for all numbers `b ≥ 1` and `m`, there exists a pseudoprime `n` to base `b` such that `m ≤ n`. This form is similar to `Nat.exists_infinite_primes`.
```

### PM04 `Nat.exists_prime_gt_modEq_one`

Source: [PrimesCongruentOne.lean, line 30](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/PrimesCongruentOne.lean#L30).

```text
{k : ℕ} (n : ℕ) (hk0 : k ≠ 0) : ∃ p : ℕ, Nat.Prime p ∧ n < p ∧ p ≡ 1 [MOD k]
```

Library's text:

```text
For any positive `k : ℕ` there exists an arbitrarily large prime `p` such that `p ≡ 1 [MOD k]`.
```

### PM05 `Nat.exists_prime_lt_and_le_two_mul`

Source: [Bertrand.lean, line 224](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/Bertrand.lean#L224).

```text
(n : ℕ) (hn0 : n ≠ 0) : ∃ p, Nat.Prime p ∧ n < p ∧ p ≤ 2 * n
```

Library's text:

```text
**Bertrand's Postulate**: For any positive natural number, there is a prime which is greater than it, but no more than twice as large.
```

### PM06 `Nat.exists_prime_lt_and_le_two_mul_eventually`

Source: [Bertrand.lean, line 198](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/Bertrand.lean#L198).

```text
(n : ℕ) (n_large : 512 ≤ n) : ∃ p : ℕ, p.Prime ∧ n < p ∧ p ≤ 2 * n
```

Library's text:

```text
Proves that **Bertrand's postulate** holds for all sufficiently large `n`.
```

### PM07 `Nat.exists_prime_lt_and_le_two_mul_succ`

Source: [Bertrand.lean, line 215](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/Bertrand.lean#L215).

```text
{n} (q) {p : ℕ} (prime_p : Nat.Prime p) (covering : p ≤ 2 * q) (H : n < q → ∃ p : ℕ, p.Prime ∧ n < p ∧ p ≤ 2 * n) (hn : n < p) : ∃ p : ℕ, p.Prime ∧ n < p ∧ p ≤ 2 * n
```

Library's text:

```text
Proves that Bertrand's postulate holds over all positive naturals less than n by identifying a descending list of primes, each no more than twice the next, such that the list contains a witness for each number ≤ n.
```

### PM08 `Nat.forall_exists_prime_gt_and_eq_mod`

Source: [PrimesInAP.lean, line 443](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/LSeries/PrimesInAP.lean#L443).

```text
(ha : IsUnit a) (n : ℕ) : ∃ p > n, p.Prime ∧ (p : ZMod q) = a
```

Library's text:

```text
**Dirichlet's Theorem** on primes in arithmetic progression: if `q` is a positive integer and `a : ZMod q` is a unit, then there are infinitely many prime numbers `p` such that `(p : ZMod q) = a`.
```

### PM09 `Nat.forall_exists_prime_gt_and_modEq`

Source: [PrimesInAP.lean, line 463](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/LSeries/PrimesInAP.lean#L463).

```text
(n : ℕ) {q a : ℕ} (hq : q ≠ 0) (h : a.Coprime q) : ∃ p > n, p.Prime ∧ p ≡ a [MOD q]
```

Library's text:

```text
**Dirichlet's Theorem** on primes in arithmetic progression: if `q` is a positive integer and `a : ℕ` is coprime to `q`, then there are infinitely many prime numbers `p` such that `p ≡ a mod q`.
```

### PM10 `Nat.forall_exists_prime_gt_and_zmodEq`

Source: [PrimesInAP.lean, line 451](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/LSeries/PrimesInAP.lean#L451).

```text
(n : ℕ) {q : ℕ} {a : ℤ} (hq : q ≠ 0) (h : IsCoprime a q) : ∃ p > n, p.Prime ∧ p ≡ a [ZMOD q]
```

Library's text:

```text
**Dirichlet's Theorem** on primes in arithmetic progression: if `q` is a positive integer and `a : ℤ` is coprime to `q`, then there are infinitely many prime numbers `p` such that `p ≡ a mod q`.
```

### PM11 `Nat.infinite_setOfPred_prime`

Source: [PrimeFin.lean, line 30](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Data/Nat/PrimeFin.lean#L30).

```text
: { p | Prime p }.Infinite
```

Library's text:

```text
A version of `Nat.exists_infinite_primes` using the `Set.Infinite` predicate.
```

### PM12 `Nat.infinite_setOfPred_prime_and_eq_mod`

Source: [PrimesInAP.lean, line 431](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/LSeries/PrimesInAP.lean#L431).

```text
(ha : IsUnit a) : {p : ℕ | p.Prime ∧ (p : ZMod q) = a}.Infinite
```

Library's text:

```text
**Dirichlet's Theorem** on primes in arithmetic progression: if `q` is a positive integer and `a : ZMod q` is a unit, then there are infinitely many prime numbers `p` such that `(p : ZMod q) = a`.
```

### PM13 `Nat.infinite_setOfPred_prime_and_modEq`

Source: [PrimesInAP.lean, line 475](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/LSeries/PrimesInAP.lean#L475).

```text
{q a : ℕ} (hq : q ≠ 0) (h : a.Coprime q) : Set.Infinite {p : ℕ | p.Prime ∧ p ≡ a [MOD q]}
```

Library's text:

```text
none
```

### PM14 `Nat.infinite_setOfPred_prime_modEq_one`

Source: [PrimesCongruentOne.lean, line 70](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/PrimesCongruentOne.lean#L70).

```text
{k : ℕ} (hk0 : k ≠ 0) : Set.Infinite {p : ℕ | Nat.Prime p ∧ p ≡ 1 [MOD k]}
```

Library's text:

```text
For any positive `k : ℕ` there are infinitely many primes `p` such that `p ≡ 1 [MOD k]`.
```

### PM15 `Nat.infinite_setOfPred_pseudoprimes`

Source: [FermatPsp.lean, line 351](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/FermatPsp.lean#L351).

```text
{b : ℕ} (h : 1 ≤ b) : Set.Infinite { n : ℕ | FermatPsp n b }
```

Library's text:

```text
Infinite set variant of `Nat.exists_infinite_pseudoprimes`
```

### PM16 `Nat.not_bddAbove_setOfPred_prime`

Source: [Infinite.lean, line 47](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Data/Nat/Prime/Infinite.lean#L47).

```text
: ¬BddAbove { p | Prime p }
```

Library's text:

```text
A version of `Nat.exists_infinite_primes` using the `BddAbove` predicate.
```

### PM17 `Nat.Primes.infinite`

Source: [PrimeFin.lean, line 35](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Data/Nat/PrimeFin.lean#L35).

```text
: Infinite Primes
```

Library's text:

```text
none
```

### PM18 `not_summable_one_div_on_primes`

Source: [SumPrimeReciprocals.lean, line 102](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/NumberTheory/SumPrimeReciprocals.lean#L102).

```text
: ¬ Summable (indicator {p | p.Prime} (fun n : ℕ ↦ (1 : ℝ) / n))
```

Library's text:

```text
The sum over the reciprocals of the primes diverges.
```

### PM19 `Theorems100.Real.tendsto_sum_one_div_prime_atTop`

Source: [SumOfPrimeReciprocalsDiverges.lean, line 198](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Archive/Wiedijk100Theorems/SumOfPrimeReciprocalsDiverges.lean#L198).

```text
: Tendsto (fun n => ∑ p ∈ range n with p.Prime, 1 / (p : ℝ)) atTop atTop
```

Library's text:

```text
none
```

## The intermediate value theorem (list number 79): set.mm

13 candidates, in alphabetical order.

### VS01 `dvivth`

Source: set.mm, line 374839.

```text
|- ( ph -> M e. ( A (,) B ) )
|- ( ph -> N e. ( A (,) B ) )
|- ( ph -> F e. ( ( A (,) B ) -cn-> RR ) )
|- ( ph -> dom ( RR _D F ) = ( A (,) B ) )
---
|- ( ph -> ( ( ( RR _D F ) ` M ) [,] ( ( RR _D F ) ` N ) ) C_ ran ( RR _D F ) )
```

Library's text:

```text
Darboux' theorem, or the intermediate value theorem for derivatives. A differentiable function's derivative satisfies the intermediate value property, even though it may not be continuous (so that ~ ivthicc does not directly apply). (Contributed by Mario Carneiro, 24-Feb-2015.)
```

### VS02 `evthicc2`

Source: set.mm, line 360055.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> A <_ B )
|- ( ph -> F e. ( ( A [,] B ) -cn-> RR ) )
---
|- ( ph -> E. x e. RR E. y e. RR ran F = ( x [,] y ) )
```

Library's text:

```text
Combine ~ ivthicc with ~ evthicc to exactly describe the image of a closed interval. (Contributed by Mario Carneiro, 19-Feb-2015.)
```

### VS03 `ivth`

Source: set.mm, line 359921.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` A ) < U /\ U < ( F ` B ) ) )
---
|- ( ph -> E. c e. ( A (,) B ) ( F ` c ) = U )
```

Library's text:

```text
The intermediate value theorem, increasing case. This is Metamath 100 proof #79. (Contributed by Paul Chapman, 22-Jan-2008.) (Proof shortened by Mario Carneiro, 30-Apr-2014.)
```

### VS04 `ivth2`

Source: set.mm, line 359932.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` B ) < U /\ U < ( F ` A ) ) )
---
|- ( ph -> E. c e. ( A (,) B ) ( F ` c ) = U )
```

Library's text:

```text
The intermediate value theorem, decreasing case. (Contributed by Paul Chapman, 22-Jan-2008.) (Revised by Mario Carneiro, 30-Apr-2014.)
```

### VS05 `ivthALT`

Source: set.mm, line 609322.

```text
|- ( ( ( A e. RR /\ B e. RR /\ U e. RR ) /\ A < B /\ ( ( A [,] B ) C_ D /\ D C_ CC /\ ( F e. ( D -cn-> CC ) /\ ( F " ( A [,] B ) ) C_ RR /\ U e. ( ( F ` A ) (,) ( F ` B ) ) ) ) ) -> E. x e. ( A (,) B ) ( F ` x ) = U )
```

Library's text:

```text
An alternate proof of the Intermediate Value Theorem ~ ivth using topology. (Contributed by Jeff Hankins, 17-Aug-2009.) (Revised by Mario Carneiro, 15-Dec-2013.) (New usage is discouraged.) (Proof modification is discouraged.)
```

### VS06 `ivthicc`

Source: set.mm, line 360002.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> M e. ( A [,] B ) )
|- ( ph -> N e. ( A [,] B ) )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
---
|- ( ph -> ( ( F ` M ) [,] ( F ` N ) ) C_ ran F )
```

Library's text:

```text
The interval between any two points of a continuous real function is contained in the range of the function. Equivalently, the range of a continuous real function is convex. (Contributed by Mario Carneiro, 12-Aug-2014.)
```

### VS07 `ivthle`

Source: set.mm, line 359955.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` A ) <_ U /\ U <_ ( F ` B ) ) )
---
|- ( ph -> E. c e. ( A [,] B ) ( F ` c ) = U )
```

Library's text:

```text
The intermediate value theorem with weak inequality, increasing case. (Contributed by Mario Carneiro, 12-Aug-2014.)
```

### VS08 `ivthle2`

Source: set.mm, line 359973.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` B ) <_ U /\ U <_ ( F ` A ) ) )
---
|- ( ph -> E. c e. ( A [,] B ) ( F ` c ) = U )
```

Library's text:

```text
The intermediate value theorem with weak inequality, decreasing case. (Contributed by Mario Carneiro, 12-May-2014.)
```

### VS09 `ivthlem1`

Source: set.mm, line 359799.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` A ) < U /\ U < ( F ` B ) ) )
|- S = { x e. ( A [,] B ) | ( F ` x ) <_ U }
---
|- ( ph -> ( A e. S /\ A. z e. S z <_ B ) )
```

Library's text:

```text
Lemma for ~ ivth . The set ` S ` of all ` x ` values with ` ( F `` x ) ` less than ` U ` is lower bounded by ` A ` and upper bounded by ` B ` . (Contributed by Mario Carneiro, 17-Jun-2014.)
```

### VS10 `ivthlem2`

Source: set.mm, line 359813.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` A ) < U /\ U < ( F ` B ) ) )
|- S = { x e. ( A [,] B ) | ( F ` x ) <_ U }
|- C = sup ( S , RR , < )
---
|- ( ph -> -. ( F ` C ) < U )
```

Library's text:

```text
Lemma for ~ ivth . Show that the supremum of ` S ` cannot be less than ` U ` . If it was, continuity of ` F ` implies that there are points just above the supremum that are also less than ` U ` , a contradiction. (Contributed by Mario Carneiro, 17-Jun-2014.)
```

### VS11 `ivthlem3`

Source: set.mm, line 359870.

```text
|- ( ph -> A e. RR )
|- ( ph -> B e. RR )
|- ( ph -> U e. RR )
|- ( ph -> A < B )
|- ( ph -> ( A [,] B ) C_ D )
|- ( ph -> F e. ( D -cn-> CC ) )
|- ( ( ph /\ x e. ( A [,] B ) ) -> ( F ` x ) e. RR )
|- ( ph -> ( ( F ` A ) < U /\ U < ( F ` B ) ) )
|- S = { x e. ( A [,] B ) | ( F ` x ) <_ U }
|- C = sup ( S , RR , < )
---
|- ( ph -> ( C e. ( A (,) B ) /\ ( F ` C ) = U ) )
```

Library's text:

```text
Lemma for ~ ivth , the intermediate value theorem. Show that ` ( F `` C ) ` cannot be greater than ` U ` , and so establish the existence of a root of the function. (Contributed by Mario Carneiro, 30-Apr-2014.) (Revised by Mario Carneiro, 17-Jun-2014.)
```

### VS12 `signsply0`

Source: set.mm, line 570300.

```text
|- D = ( deg ` F )
|- C = ( coeff ` F )
|- B = ( C ` D )
|- A = ( C ` 0 )
|- ( ph -> F e. ( Poly ` RR ) )
|- ( ph -> F =/= 0p )
|- ( ph -> ( A x. B ) < 0 )
---
|- ( ph -> E. z e. RR+ ( F ` z ) = 0 )
```

Library's text:

```text
Lemma for the rule of signs, based on Bolzano's intermediate value theorem for polynomials : If the lowest and highest coefficient ` A ` and ` B ` are of opposite signs, the polynomial admits a positive root. (Contributed by Thierry Arnoux, 19-Sep-2018.)
```

### VS13 `volivth`

Source: set.mm, line 364167.

```text
|- ( ( A e. dom vol /\ B e. ( 0 [,] ( vol ` A ) ) ) -> E. x e. dom vol ( x C_ A /\ ( vol ` x ) = B ) )
```

Library's text:

```text
The Intermediate Value Theorem for the Lebesgue volume function. For any positive ` B <_ ( vol `` A ) ` , there is a measurable subset of ` A ` whose volume is ` B ` . (Contributed by Mario Carneiro, 30-Aug-2014.)
```

## The intermediate value theorem (list number 79): Mathlib

44 candidates, in alphabetical order.

### VM01 `Continuous.surjective`

Source: [IntermediateValue.lean, line 744](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L744).

```text
{f : α → δ} (hf : Continuous f) (h_top : Tendsto f atTop atTop) (h_bot : Tendsto f atBot atBot) : Function.Surjective f
```

Library's text:

```text
A continuous function which tends to `Filter.atTop` along `Filter.atTop` and to `Filter.atBot` along `Filter.atBot` is surjective.
```

### VM02 `Continuous.surjective'`

Source: [IntermediateValue.lean, line 751](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L751).

```text
{f : α → δ} (hf : Continuous f) (h_top : Tendsto f atBot atTop) (h_bot : Tendsto f atTop atBot) : Function.Surjective f
```

Library's text:

```text
A continuous function which tends to `Filter.atBot` along `Filter.atTop` and to `Filter.atTop` along `Filter.atBot` is surjective.
```

### VM03 `ContinuousOn.surjOn_Icc`

Source: [IntermediateValue.lean, line 731](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L731).

```text
{s : Set α} [hs : OrdConnected s] {f : α → δ} (hf : ContinuousOn f s) {a b : α} (ha : a ∈ s) (hb : b ∈ s) : SurjOn f s (Icc (f a) (f b))
```

Library's text:

```text
**Intermediate value theorem**: if `f` is continuous on an order-connected set `s` and `a`, `b` are two points of this set, then `f` sends `s` to a superset of `Icc (f a) (f b)`.
```

### VM04 `ContinuousOn.surjOn_of_tendsto`

Source: [IntermediateValue.lean, line 759](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L759).

```text
{f : α → δ} {s : Set α} [OrdConnected s] (hs : s.Nonempty) (hf : ContinuousOn f s) (hbot : Tendsto (fun x : s => f x) atBot atBot) (htop : Tendsto (fun x : s => f x) atTop atTop) : SurjOn f s univ
```

Library's text:

```text
If a function `f : α → β` is continuous on a nonempty interval `s`, its restriction to `s` tends to `Filter.atBot : Filter β` along `Filter.atBot : Filter ↥s` and tends to `Filter.atTop : Filter β` along `Filter.atTop : Filter ↥s`, then the restriction of `f` to `s` is surjective. We formulate the conclusion as `Function.surjOn f s Set.univ`.
```

### VM05 `ContinuousOn.surjOn_of_tendsto'`

Source: [IntermediateValue.lean, line 769](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L769).

```text
{f : α → δ} {s : Set α} [OrdConnected s] (hs : s.Nonempty) (hf : ContinuousOn f s) (hbot : Tendsto (fun x : s => f x) atBot atTop) (htop : Tendsto (fun x : s => f x) atTop atBot) : SurjOn f s univ
```

Library's text:

```text
If a function `f : α → β` is continuous on a nonempty interval `s`, its restriction to `s` tends to `Filter.atTop : Filter β` along `Filter.atBot : Filter ↥s` and tends to `Filter.atBot : Filter β` along `Filter.atTop : Filter ↥s`, then the restriction of `f` to `s` is surjective. We formulate the conclusion as `Function.surjOn f s Set.univ`.
```

### VM06 `ContinuousOn.surjOn_uIcc`

Source: [IntermediateValue.lean, line 737](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L737).

```text
{s : Set α} [hs : OrdConnected s] {f : α → δ} (hf : ContinuousOn f s) {a b : α} (ha : a ∈ s) (hb : b ∈ s) : SurjOn f s (uIcc (f a) (f b))
```

Library's text:

```text
**Intermediate value theorem**: if `f` is continuous on an order-connected set `s` and `a`, `b` are two points of this set, then `f` sends `s` to a superset of `[f a, f b]`.
```

### VM07 `exists_mem_Icc_isFixedPt_of_surjOn`

Source: [IntermediateValue.lean, line 627](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L627).

```text
{a b : α} {f : α → α} (hf : ContinuousOn f (Icc a b)) (hle : a ≤ b) (h_surj : SurjOn f (Icc a b) (Icc a b)) : ∃ c ∈ Icc a b, IsFixedPt f c
```

Library's text:

```text
If a closed interval is contained in its own image under a continuous map `f : α → α`, then this map has a fixed point on this interval.
```

### VM08 `exists_mem_uIcc_isFixedPt_of_surjOn`

Source: [IntermediateValue.lean, line 635](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L635).

```text
{a b : α} {f : α → α} (hf : ContinuousOn f (uIcc a b)) (h_surj : SurjOn f (uIcc a b) (uIcc a b)) : ∃ c ∈ uIcc a b, IsFixedPt f c
```

Library's text:

```text
Version of `exists_mem_Icc_isFixedPt_of_surjOn` using `Set.uIcc`
```

### VM09 `intermediate_value_Icc`

Source: [IntermediateValue.lean, line 583](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L583).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Icc (f a) (f b) ⊆ f '' Icc a b
```

Library's text:

```text
**Intermediate Value Theorem** for continuous functions on closed intervals, case `f a ≤ t ≤ f b`.
```

Attribute: `wikidata Q245098`.

### VM10 `intermediate_value_Icc'`

Source: [IntermediateValue.lean, line 589](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L589).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Icc (f b) (f a) ⊆ f '' Icc a b
```

Library's text:

```text
**Intermediate Value Theorem** for continuous functions on closed intervals, case `f a ≥ t ≥ f b`.
```

### VM11 `intermediate_value_Ici`

Source: [IntermediateValue.lean, line 685](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L685).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Ici a)) (htop : Tendsto f atTop atTop) : Ici (f a) ⊆ f '' Ici a
```

Library's text:

```text
none
```

### VM12 `intermediate_value_Ici'`

Source: [IntermediateValue.lean, line 690](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L690).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Ici a)) (htop : Tendsto f atTop atBot) : Iic (f a) ⊆ f '' Ici a
```

Library's text:

```text
none
```

### VM13 `intermediate_value_Ico`

Source: [IntermediateValue.lean, line 639](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L639).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Ico (f a) (f b) ⊆ f '' Ico a b
```

Library's text:

```text
none
```

### VM14 `intermediate_value_Ico'`

Source: [IntermediateValue.lean, line 646](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L646).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Ioc (f b) (f a) ⊆ f '' Ico a b
```

Library's text:

```text
none
```

### VM15 `intermediate_value_Iic`

Source: [IntermediateValue.lean, line 695](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L695).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Iic a)) (hbot : Tendsto f atBot atBot) : Iic (f a) ⊆ f '' Iic a
```

Library's text:

```text
none
```

### VM16 `intermediate_value_Iic'`

Source: [IntermediateValue.lean, line 700](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L700).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Iic a)) (hbot : Tendsto f atBot atTop) : Ici (f a) ⊆ f '' Iic a
```

Library's text:

```text
none
```

### VM17 `intermediate_value_Iio`

Source: [IntermediateValue.lean, line 717](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L717).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Iic a)) (hbot : Tendsto f atBot atBot) : Iio (f a) ⊆ f '' Iio a
```

Library's text:

```text
none
```

### VM18 `intermediate_value_Iio'`

Source: [IntermediateValue.lean, line 723](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L723).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Iic a)) (hbot : Tendsto f atBot atTop) : Ioi (f a) ⊆ f '' Iio a
```

Library's text:

```text
none
```

### VM19 `intermediate_value_Ioc`

Source: [IntermediateValue.lean, line 653](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L653).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Ioc (f a) (f b) ⊆ f '' Ioc a b
```

Library's text:

```text
none
```

### VM20 `intermediate_value_Ioc'`

Source: [IntermediateValue.lean, line 660](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L660).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Ico (f b) (f a) ⊆ f '' Ioc a b
```

Library's text:

```text
none
```

### VM21 `intermediate_value_Ioi`

Source: [IntermediateValue.lean, line 705](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L705).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Ici a)) (htop : Tendsto f atTop atTop) : Ioi (f a) ⊆ f '' Ioi a
```

Library's text:

```text
none
```

### VM22 `intermediate_value_Ioi'`

Source: [IntermediateValue.lean, line 711](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L711).

```text
{a : α} {f : α → δ} (hf : ContinuousOn f (Ici a)) (htop : Tendsto f atTop atBot) : Iio (f a) ⊆ f '' Ioi a
```

Library's text:

```text
none
```

### VM23 `intermediate_value_Ioo`

Source: [IntermediateValue.lean, line 667](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L667).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Ioo (f a) (f b) ⊆ f '' Ioo a b
```

Library's text:

```text
none
```

### VM24 `intermediate_value_Ioo'`

Source: [IntermediateValue.lean, line 676](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L676).

```text
{a b : α} (hab : a ≤ b) {f : α → δ} (hf : ContinuousOn f (Icc a b)) : Ioo (f b) (f a) ⊆ f '' Ioo a b
```

Library's text:

```text
none
```

### VM25 `intermediate_value_uIcc`

Source: [IntermediateValue.lean, line 594](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L594).

```text
{a b : α} {f : α → δ} (hf : ContinuousOn f [[a, b]]) : [[f a, f b]] ⊆ f '' uIcc a b
```

Library's text:

```text
**Intermediate Value Theorem** for continuous functions on closed intervals, unordered case.
```

### VM26 `intermediate_value_univ`

Source: [IntermediateValue.lean, line 177](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L177).

```text
[PreconnectedSpace X] (a b : X) {f : X → α} (hf : Continuous f) : Icc (f a) (f b) ⊆ range f
```

Library's text:

```text
**Intermediate Value Theorem** for continuous functions on connected spaces.
```

### VM27 `intermediate_value_univ₂`

Source: [IntermediateValue.lean, line 73](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L73).

```text
[PreconnectedSpace X] {a b : X} {f g : X → α} (hf : Continuous f) (hg : Continuous g) (ha : f a ≤ g a) (hb : g b ≤ f b) : ∃ x, f x = g x
```

Library's text:

```text
Intermediate value theorem for two functions: if `f` and `g` are two continuous functions on a preconnected space and `f a ≤ g a` and `g b ≤ f b`, then for some `x` we have `f x = g x`.
```

### VM28 `intermediate_value_univ₂_eventually₁`

Source: [IntermediateValue.lean, line 80](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L80).

```text
[PreconnectedSpace X] {a : X} {l : Filter X} [NeBot l] {f g : X → α} (hf : Continuous f) (hg : Continuous g) (ha : f a ≤ g a) (he : g ≤ᶠ[l] f) : ∃ x, f x = g x
```

Library's text:

```text
none
```

### VM29 `intermediate_value_univ₂_eventually₂`

Source: [IntermediateValue.lean, line 85](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L85).

```text
[PreconnectedSpace X] {l₁ l₂ : Filter X} [NeBot l₁] [NeBot l₂] {f g : X → α} (hf : Continuous f) (hg : Continuous g) (he₁ : f ≤ᶠ[l₁] g) (he₂ : g ≤ᶠ[l₂] f) : ∃ x, f x = g x
```

Library's text:

```text
none
```

### VM30 `IsPreconnected.intermediate_value`

Source: [IntermediateValue.lean, line 125](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L125).

```text
{s : Set X} (hs : IsPreconnected s) {a b : X} (ha : a ∈ s) (hb : b ∈ s) {f : X → α} (hf : ContinuousOn f s) : Icc (f a) (f b) ⊆ f '' s
```

Library's text:

```text
**Intermediate Value Theorem** for continuous functions on connected sets.
```

### VM31 `IsPreconnected.intermediate_value_Ici`

Source: [IntermediateValue.lean, line 147](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L147).

```text
{s : Set X} (hs : IsPreconnected s) {a : X} {l : Filter X} (ha : a ∈ s) [NeBot l] (hl : l ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) (ht : Tendsto f l atTop) : Ici (f a) ⊆ f '' s
```

Library's text:

```text
none
```

### VM32 `IsPreconnected.intermediate_value_Ico`

Source: [IntermediateValue.lean, line 129](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L129).

```text
{s : Set X} (hs : IsPreconnected s) {a : X} {l : Filter X} (ha : a ∈ s) [NeBot l] (hl : l ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) {v : α} (ht : Tendsto f l (𝓝 v)) : Ico (f a) v ⊆ f '' s
```

Library's text:

```text
none
```

### VM33 `IsPreconnected.intermediate_value_Iic`

Source: [IntermediateValue.lean, line 152](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L152).

```text
{s : Set X} (hs : IsPreconnected s) {a : X} {l : Filter X} (ha : a ∈ s) [NeBot l] (hl : l ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) (ht : Tendsto f l atBot) : Iic (f a) ⊆ f '' s
```

Library's text:

```text
none
```

### VM34 `IsPreconnected.intermediate_value_Iii`

Source: [IntermediateValue.lean, line 170](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L170).

```text
{s : Set X} (hs : IsPreconnected s) {l₁ l₂ : Filter X} [NeBot l₁] [NeBot l₂] (hl₁ : l₁ ≤ 𝓟 s) (hl₂ : l₂ ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) (ht₁ : Tendsto f l₁ atBot) (ht₂ : Tendsto f l₂ atTop) : univ ⊆ f '' s
```

Library's text:

```text
none
```

### VM35 `IsPreconnected.intermediate_value_Iio`

Source: [IntermediateValue.lean, line 164](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L164).

```text
{s : Set X} (hs : IsPreconnected s) {l₁ l₂ : Filter X} [NeBot l₁] [NeBot l₂] (hl₁ : l₁ ≤ 𝓟 s) (hl₂ : l₂ ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) {v : α} (ht₁ : Tendsto f l₁ atBot) (ht₂ : Tendsto f l₂ (𝓝 v)) : Iio v ⊆ f '' s
```

Library's text:

```text
none
```

### VM36 `IsPreconnected.intermediate_value_Ioc`

Source: [IntermediateValue.lean, line 134](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L134).

```text
{s : Set X} (hs : IsPreconnected s) {a : X} {l : Filter X} (ha : a ∈ s) [NeBot l] (hl : l ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) {v : α} (ht : Tendsto f l (𝓝 v)) : Ioc v (f a) ⊆ f '' s
```

Library's text:

```text
none
```

### VM37 `IsPreconnected.intermediate_value_Ioi`

Source: [IntermediateValue.lean, line 158](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L158).

```text
{s : Set X} (hs : IsPreconnected s) {l₁ l₂ : Filter X} [NeBot l₁] [NeBot l₂] (hl₁ : l₁ ≤ 𝓟 s) (hl₂ : l₂ ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) {v : α} (ht₁ : Tendsto f l₁ (𝓝 v)) (ht₂ : Tendsto f l₂ atTop) : Ioi v ⊆ f '' s
```

Library's text:

```text
none
```

### VM38 `IsPreconnected.intermediate_value_Ioo`

Source: [IntermediateValue.lean, line 140](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L140).

```text
{s : Set X} (hs : IsPreconnected s) {l₁ l₂ : Filter X} [NeBot l₁] [NeBot l₂] (hl₁ : l₁ ≤ 𝓟 s) (hl₂ : l₂ ≤ 𝓟 s) {f : X → α} (hf : ContinuousOn f s) {v₁ v₂ : α} (ht₁ : Tendsto f l₁ (𝓝 v₁)) (ht₂ : Tendsto f l₂ (𝓝 v₂)) : Ioo v₁ v₂ ⊆ f '' s
```

Library's text:

```text
none
```

### VM39 `IsPreconnected.intermediate_value₂`

Source: [IntermediateValue.lean, line 95](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L95).

```text
{s : Set X} (hs : IsPreconnected s) {a b : X} (ha : a ∈ s) (hb : b ∈ s) {f g : X → α} (hf : ContinuousOn f s) (hg : ContinuousOn g s) (ha' : f a ≤ g a) (hb' : g b ≤ f b) : ∃ x ∈ s, f x = g x
```

Library's text:

```text
Intermediate value theorem for two functions: if `f` and `g` are two functions continuous on a preconnected set `s` and for some `a b ∈ s` we have `f a ≤ g a` and `g b ≤ f b`, then for some `x ∈ s` we have `f x = g x`.
```

### VM40 `IsPreconnected.intermediate_value₂_eventually₁`

Source: [IntermediateValue.lean, line 104](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L104).

```text
{s : Set X} (hs : IsPreconnected s) {a : X} {l : Filter X} (ha : a ∈ s) [NeBot l] (hl : l ≤ 𝓟 s) {f g : X → α} (hf : ContinuousOn f s) (hg : ContinuousOn g s) (ha' : f a ≤ g a) (he : g ≤ᶠ[l] f) : ∃ x ∈ s, f x = g x
```

Library's text:

```text
none
```

### VM41 `IsPreconnected.intermediate_value₂_eventually₂`

Source: [IntermediateValue.lean, line 113](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L113).

```text
{s : Set X} (hs : IsPreconnected s) {l₁ l₂ : Filter X} [NeBot l₁] [NeBot l₂] (hl₁ : l₁ ≤ 𝓟 s) (hl₂ : l₂ ≤ 𝓟 s) {f g : X → α} (hf : ContinuousOn f s) (hg : ContinuousOn g s) (he₁ : f ≤ᶠ[l₁] g) (he₂ : g ≤ᶠ[l₂] f) : ∃ x ∈ s, f x = g x
```

Library's text:

```text
none
```

### VM42 `mem_range_of_exists_le_of_exists_ge`

Source: [IntermediateValue.lean, line 181](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Topology/Order/IntermediateValue.lean#L181).

```text
[PreconnectedSpace X] {c : α} {f : X → α} (hf : Continuous f) (h₁ : ∃ a, f a ≤ c) (h₂ : ∃ b, c ≤ f b) : c ∈ range f
```

Library's text:

```text
**Intermediate Value Theorem** for continuous functions on connected spaces.
```

### VM43 `SimpleGraph.Walk.mem_darts_hasse_of_ge_of_le_of_le`

Source: [Hasse.lean, line 122](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Combinatorics/SimpleGraph/Hasse.lean#L122).

```text
{u v : α} (w : (hasse α).Walk u v) {d : (hasse α).Dart} (hu : u ≤ d.fst) (hd : d.fst ≤ d.snd) (hv : d.snd ≤ v) : d ∈ w.darts
```

Library's text:

```text
A discrete form of the intermediate value theorem – a walk in a linear graph visits all of the darts between its endpoints, oriented from the walk's start to its end.
```

### VM44 `SimpleGraph.Walk.mem_support_hasse_of_ge_of_le`

Source: [Hasse.lean, line 112](https://github.com/leanprover-community/mathlib4/blob/6ab08a033f29692d52a38863426c26b85ddbd89e/Mathlib/Combinatorics/SimpleGraph/Hasse.lean#L112).

```text
{u v : α} (w : (hasse α).Walk u v) {x : α} (hu : u ≤ x) (hv : x ≤ v) : x ∈ w.support
```

Library's text:

```text
A discrete form of the intermediate value theorem – a walk in a linear graph visits all of the vertices between its endpoints.
```

## Matches left out

| Name                                                         | Library | Reason                                |
| ------------------------------------------------------------ | ------- | ------------------------------------- |
| `ACF_zero_realize_iff_infinite_ACF_prime_realize`            | Mathlib | field characteristics                 |
| `Nat.infinite_setOf_prime`                                   | Mathlib | deprecated name of a listed candidate |
| `Nat.infinite_setOf_prime_and_eq_mod`                        | Mathlib | deprecated name of a listed candidate |
| `Nat.infinite_setOf_prime_and_modEq`                         | Mathlib | deprecated name of a listed candidate |
| `Nat.infinite_setOf_prime_modEq_one`                         | Mathlib | deprecated name of a listed candidate |
| `Nat.infinite_setOf_pseudoprimes`                            | Mathlib | deprecated name of a listed candidate |
| `Nat.not_bddAbove_setOf_prime`                               | Mathlib | deprecated name of a listed candidate |
| `exists_ideal_over_prime_of_isIntegral`                      | Mathlib | prime ideals                          |
| `exists_ideal_over_prime_of_isIntegral_of_isPrime`           | Mathlib | prime ideals                          |
| `fltoprmlem1`                                                | set.mm  | a prime factor, not a further prime   |
| `summable_and_hasSum_factoredNumbers_prod_filter_prime_tsum` | Mathlib | products over primes                  |
| `summable_and_hasSum_smoothNumbers_prod_primesBelow_tsum`    | Mathlib | products over primes                  |
