import Mathlib.Data.Nat.GCD.BigOperators
import Mathlib.Data.Nat.Squarefree
import Mathlib.Data.ZMod.Basic
import Mathlib.FieldTheory.Finite.Basic
import Mathlib.GroupTheory.OrderOfElement
import Mathlib.Tactic
import Mathlib.Tactic.Primality.Lucas

open scoped BigOperators

namespace A353409

/-- The multiplicative order of 2 modulo n. Positivity is required for qualifying orders. -/
noncomputable def baseOrder (n : ℕ) : ℕ := orderOf (2 : ZMod n)

def UniformOrder (n L : ℕ) : Prop :=
  0 < L ∧ ∀ d : ℕ, d ∣ n → 1 < d → baseOrder d = L

def Qualifies (n k : ℕ) : Prop :=
  n ≠ 0 ∧ 2 ≤ k ∧ n.primeFactors.card = k ∧ ∃ L, UniformOrder n L

theorem order_dvd_order {d n : ℕ} (h : d ∣ n) : baseOrder d ∣ baseOrder n := by
  unfold baseOrder
  apply orderOf_dvd_of_pow_eq_one
  have hn : (2 ^ orderOf (2 : ZMod n) : ℕ) ≡ 1 [MOD n] := by
    apply (ZMod.natCast_eq_natCast_iff _ _ _).1
    simp
  have hd := (ZMod.natCast_eq_natCast_iff _ _ _).2 (hn.of_dvd h)
  simpa using hd

/-- The radical preserves both the distinct-prime count and the common order. -/
theorem radical_qualifies {n k : ℕ} (h : Qualifies n k) :
    Qualifies (∏ p ∈ n.primeFactors, p) k := by
  obtain ⟨_, hk, hcard, L, hL, hall⟩ := h
  refine ⟨Finset.prod_ne_zero_iff.2 (fun p hp => (Nat.prime_of_mem_primeFactors hp).ne_zero),
    hk, ?_, L, hL, ?_⟩
  · simpa only [Nat.primeFactors_prod_primeFactors] using hcard
  · exact fun d hd hgt => hall d (hd.trans n.prod_primeFactors_dvd) hgt

theorem radical_le {n : ℕ} (hn : 0 < n) : (∏ p ∈ n.primeFactors, p) ≤ n :=
  Nat.le_of_dvd hn n.prod_primeFactors_dvd

private theorem modEq_prod_of_primes {s : Finset ℕ} {a b : ℕ}
    (hp : ∀ p ∈ s, Nat.Prime p) (hc : ∀ p ∈ s, a ≡ b [MOD p]) :
    a ≡ b [MOD ∏ p ∈ s, p] := by
  classical
  induction s using Finset.induction_on with
  | empty => simp [Nat.ModEq, Nat.mod_one]
  | @insert p s hps ih =>
    have hp' := hp p (Finset.mem_insert_self p s)
    have hcop : p.Coprime (∏ q ∈ s, q) := by
      apply Nat.coprime_prod_right_iff.2
      intro q hq
      exact (Nat.coprime_primes hp' (hp q (Finset.mem_insert_of_mem hq))).2
        (by rintro rfl; exact hps hq)
    rw [Finset.prod_insert hps]
    exact (Nat.modEq_and_modEq_iff_modEq_mul hcop).1
      ⟨hc p (Finset.mem_insert_self p s),
        ih (fun q hq => hp q (Finset.mem_insert_of_mem hq))
          (fun q hq => hc q (Finset.mem_insert_of_mem hq))⟩

/-- A product of distinct primes of the same positive order has that order at every divisor > 1. -/
theorem uniformOrder_prime_product {s : Finset ℕ} {L : ℕ}
    (hL : 0 < L) (hp : ∀ p ∈ s, Nat.Prime p) (ho : ∀ p ∈ s, baseOrder p = L) :
    UniformOrder (∏ p ∈ s, p) L := by
  refine ⟨hL, ?_⟩
  intro d hd hd1
  have hpow : 2 ^ L ≡ 1 [MOD ∏ p ∈ s, p] := by
    apply modEq_prod_of_primes hp
    intro p hp'
    apply (ZMod.natCast_eq_natCast_iff _ _ _).1
    have h := pow_orderOf_eq_one (2 : ZMod p)
    change (2 : ZMod p) ^ baseOrder p = 1 at h
    rw [ho p hp'] at h
    simpa using h
  have hdiv : baseOrder d ∣ L := by
    apply orderOf_dvd_of_pow_eq_one
    have h := (ZMod.natCast_eq_natCast_iff _ _ _).2 (hpow.of_dvd hd)
    simpa using h
  obtain ⟨p, hp', hpd⟩ := Nat.exists_prime_and_dvd (by omega : d ≠ 1)
  have hprod : (∏ p ∈ s, p) ≠ 0 :=
    Finset.prod_ne_zero_iff.2 fun q hq => (hp q hq).ne_zero
  have hm : p ∈ (∏ p ∈ s, p).primeFactors :=
    Nat.mem_primeFactors.mpr ⟨hp', hpd.trans hd, hprod⟩
  rw [Nat.primeFactors_prod hp] at hm
  have hpord := order_dvd_order hpd
  rw [ho p hm] at hpord
  exact Nat.dvd_antisymm hdiv hpord

/-- No product at most N is missed by the smallest-prime cutoff. -/
theorem exists_factor_at_most_cutoff {s : Finset ℕ} {B N : ℕ}
    (hroot : N < (B + 1) ^ s.card) (hprod : (∏ p ∈ s, p) ≤ N) :
    ∃ p ∈ s, p ≤ B := by
  by_contra! h
  have hlower : (B + 1) ^ s.card ≤ ∏ p ∈ s, p := by
    rw [← Finset.prod_const]
    exact Finset.prod_le_prod (fun p hp => by
      have := h p hp
      omega)
  exact (not_lt_of_ge (hlower.trans hprod)) hroot

/-- Bound a completion whose unseen factors all exceed the checked ceiling. -/
theorem completion_lower_bound {s : Finset ℕ} {X K : ℕ} (h : ∀ p ∈ s, X < p) :
    K * (X + 1) ^ s.card ≤ K * ∏ p ∈ s, p := by
  apply Nat.mul_le_mul_left
  rw [← Finset.prod_const]
  exact Finset.prod_le_prod (fun p hp => by
    have := h p hp
    omega)

/-- A checked search over common-order prime sets implies global minimality.

The hypothesis `checked` is the exhaustiveness obligation for the computational search. -/
theorem minimum_from_search {N k B : ℕ} (hw : Qualifies N k)
    (hroot : N < (B + 1) ^ k)
    (checked : ∀ s : Finset ℕ, s.card = k → (∀ p ∈ s, p.Prime) →
      (∃ p ∈ s, p ≤ B) → (∃ L, 0 < L ∧ ∀ p ∈ s, baseOrder p = L) →
      N ≤ ∏ p ∈ s, p) :
    IsLeast {n | Qualifies n k} N := by
  refine ⟨hw, ?_⟩
  intro n hn
  obtain ⟨hn0, _, hcard, L, hL, hord⟩ := hn
  by_contra! hsmall
  have hrad := radical_le (Nat.pos_of_ne_zero hn0)
  have hcut : N < (B + 1) ^ n.primeFactors.card := by simpa only [hcard] using hroot
  have hleast := checked n.primeFactors hcard
    (fun p hp => Nat.prime_of_mem_primeFactors hp)
    (exists_factor_at_most_cutoff hcut (hrad.trans hsmall.le))
    ⟨L, hL, fun p hp =>
      hord p (Nat.mem_primeFactors.mp hp).2.1 (Nat.prime_of_mem_primeFactors hp).one_lt⟩
  exact (not_lt_of_ge (hleast.trans hrad)) hsmall

/-- Check that intervals are nonempty, adjacent, and run through an inclusive final point. -/
def adjacent (first : ℕ) (blocks : List (ℕ × ℕ)) (last : ℕ) : Bool :=
  match blocks with
  | [] => first == last + 1
  | (a, b) :: tail => (a == first) && (decide (first ≤ b) && adjacent (b + 1) tail last)

theorem covered_by_adjacent {first last : ℕ} {blocks : List (ℕ × ℕ)}
    (h : adjacent first blocks last = true) {j : ℕ} (hfirst : first ≤ j) (hlast : j ≤ last) :
    ∃ block ∈ blocks, block.1 ≤ j ∧ j ≤ block.2 := by
  induction blocks generalizing first with
  | nil =>
    simp [adjacent] at h
    omega
  | cons head tail ih =>
    obtain ⟨a, b⟩ := head
    simp [adjacent] at h
    obtain ⟨rfl, hab, htail⟩ := h
    by_cases hj : j ≤ b
    · exact ⟨(a, b), by simp, hfirst, hj⟩
    · obtain ⟨block, hmem, hleft, hright⟩ := ih htail (by omega)
      exact ⟨block, List.mem_cons_of_mem _ hmem, hleft, hright⟩

open Mathlib.Tactic.Primality in
theorem order_certificate {p L : ℕ} {fs : List (ℕ × ℕ)}
    (hprime : ∀ f ∈ fs, f.1.Prime) (hprod : (fs.map fun f => f.1 ^ f.2).prod = L)
    (hpow : powMod 2 L p = 1 % p)
    (hexact : ∀ f ∈ fs, powMod 2 (L / f.1) p ≠ 1 % p) :
    baseOrder p = L := by
  apply orderOf_eq_of_pow_and_pow_div_prime
  · have h : (2 ^ L : ℕ) ≡ 1 [MOD p] := by simpa only [powMod_def, Nat.ModEq] using hpow
    simpa using (ZMod.natCast_eq_natCast_iff _ _ _).2 h
  · intro q hq hqd heq
    obtain ⟨_, hj, hqf⟩ := hq.prime.dvd_prod_iff.mp (hprod ▸ hqd)
    obtain ⟨f, hf, rfl⟩ := List.mem_map.mp hj
    have he : q = f.1 :=
      (Nat.prime_dvd_prime_iff_eq hq (hprime f hf)).mp (hq.dvd_of_dvd_pow hqf)
    rw [he] at heq
    apply hexact f hf
    rw [powMod_def]
    apply (ZMod.natCast_eq_natCast_iff' _ _ _).1
    simpa using heq

theorem witness_from_prime_list {ps : List ℕ} {k N L : ℕ}
    (hd : ps.Nodup) (hlen : ps.length = k) (hk : 2 ≤ k)
    (hprod : ps.prod = N) (hL : 0 < L)
    (hp : ∀ p ∈ ps, p.Prime) (ho : ∀ p ∈ ps, baseOrder p = L) :
    Qualifies N k := by
  classical
  have hproducts : (∏ p ∈ ps.toFinset, p) = N := by
    rw [List.prod_toFinset _ hd, List.map_id', hprod]
  rw [← hproducts]
  have hprime : ∀ p ∈ ps.toFinset, Nat.Prime p :=
    fun p hp' => hp p (List.mem_toFinset.mp hp')
  refine ⟨Finset.prod_ne_zero_iff.2 (fun p hp' => (hprime p hp').ne_zero), hk, ?_, L,
    uniformOrder_prime_product hL hprime (fun p hp' => ho p (List.mem_toFinset.mp hp'))⟩
  rw [Nat.primeFactors_prod hprime, List.toFinset_card_of_nodup hd, hlen]

/-- The half-power screen can discard no prime of exact even order. -/
theorem half_power_of_even_order {p e : ℕ} (hp : p.Prime) (he : 0 < e)
    (ho : baseOrder p = 2 * e) : (2 : ZMod p) ^ e = -1 := by
  let _ : Fact p.Prime := ⟨hp⟩
  have hsq : (2 : ZMod p) ^ e * (2 : ZMod p) ^ e = 1 := by
    have h := pow_orderOf_eq_one (2 : ZMod p)
    change (2 : ZMod p) ^ baseOrder p = 1 at h
    rw [ho, Nat.mul_comm 2 e, pow_mul, pow_two] at h
    exact h
  rcases mul_self_eq_one_iff.mp hsq with h | h
  · have hd : baseOrder p ∣ e := orderOf_dvd_of_pow_eq_one h
    rw [ho] at hd
    have := Nat.le_of_dvd he hd
    omega
  · exact h

def candidate10 : ℕ :=
  220234821729163723760451202150015761392848131842422766258893226606689972831789742141

def nineProduct : ℕ :=
  369637 * 739273 * 1108909 * 8131993 * 12197989 * 20699617 * 137134957 * 1149937597 *
    12770184529

theorem exceptional_cutoff : candidate10 / nineProduct = 175769141987274288 := by decide

/-- Every possible tenth prime above the sieve frontier is in the logged progression interval. -/
theorem exceptional_interval {j : ℕ} (hlo : 10 ^ 9 < 369636 * j + 1)
    (hhi : nineProduct * (369636 * j + 1) ≤ candidate10) :
    2706 ≤ j ∧ j ≤ 475519543516 := by
  have hpos : 0 < nineProduct := by decide
  have hbound : 369636 * j + 1 ≤ candidate10 / nineProduct :=
    (Nat.le_div_iff_mul_le hpos).2 (by simpa [Nat.mul_comm] using hhi)
  rw [exceptional_cutoff] at hbound
  omega

/-- Every eligible prime above the sieve frontier belongs to the scanned progression. -/
theorem exceptional_prime_in_range {p : ℕ} (hp : p.Prime) (ho : baseOrder p = 369636)
    (hlo : 10 ^ 9 < p) (hhi : nineProduct * p ≤ candidate10) :
    ∃ j, p = 369636 * j + 1 ∧ 2706 ≤ j ∧ j ≤ 475519543516 := by
  let _ : Fact p.Prime := ⟨hp⟩
  have hsmall : 2 < p := by omega
  have hne : (2 : ZMod p) ≠ 0 := by
    intro h
    have hz := (ZMod.natCast_eq_natCast_iff' 2 0 p).1 (by simpa using h)
    simp [Nat.mod_eq_of_lt hsmall] at hz
  have hd : baseOrder p ∣ p - 1 := ZMod.orderOf_dvd_card_sub_one hne
  rw [ho] at hd
  obtain ⟨j, hj⟩ := hd
  have heq : p = 369636 * j + 1 := by omega
  refine ⟨j, heq, ?_⟩
  exact exceptional_interval (by simpa only [← heq] using hlo)
    (by simpa only [← heq] using hhi)

end A353409
