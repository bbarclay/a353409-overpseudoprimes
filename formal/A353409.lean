import Mathlib.Data.List.Sublists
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

/-- A minimum positive product contains every allowed factor smaller than a chosen one. -/
theorem minimum_factors_downward {allowed : ℕ → Prop} {s : Finset ℕ} {p q : ℕ}
    (hallowed : ∀ x ∈ s, allowed x) (hpos : ∀ x ∈ s, 0 < x)
    (hmin : ∀ t : Finset ℕ, t.card = s.card → (∀ x ∈ t, allowed x) →
      (∏ x ∈ s, x) ≤ ∏ x ∈ t, x)
    (hp : allowed p) (hq : q ∈ s) (hlt : p < q) : p ∈ s := by
  classical
  by_contra hpout
  have herase : p ∉ s.erase q := fun hm => hpout (Finset.mem_of_mem_erase hm)
  have hcard : (insert p (s.erase q)).card = s.card := by
    rw [Finset.card_insert_of_notMem herase, Finset.card_erase_of_mem hq]
    have := Finset.card_pos.mpr (⟨q, hq⟩ : s.Nonempty)
    omega
  have hreplace := hmin (insert p (s.erase q)) hcard (by
    intro x hx
    rcases Finset.mem_insert.mp hx with rfl | he
    · exact hp
    · exact hallowed x (Finset.mem_of_mem_erase he))
  have hrest : 0 < ∏ x ∈ s.erase q, x :=
    Finset.prod_pos fun x hx => hpos x (Finset.mem_of_mem_erase hx)
  have hsplit : (∏ x ∈ s.erase q, x) * q = ∏ x ∈ s, x := by
    simpa only [id_eq] using Finset.prod_erase_mul s id hq
  rw [Finset.prod_insert herase, ← hsplit] at hreplace
  rw [mul_comm p] at hreplace
  exact (not_lt_of_ge hreplace) (Nat.mul_lt_mul_of_pos_left hlt hrest)

/-- An odd prime of order L is 1 modulo lcm(2,L), the stride used in the search. -/
theorem prime_progression {p L : ℕ} (hp : p.Prime) (htwo : 2 < p)
    (horder : baseOrder p = L) : ∃ j, p = Nat.lcm 2 L * j + 1 := by
  let _ : Fact p.Prime := ⟨hp⟩
  have hne : (2 : ZMod p) ≠ 0 := by
    intro h
    have hz := (ZMod.natCast_eq_natCast_iff' 2 0 p).1 (by simpa using h)
    simp [Nat.mod_eq_of_lt htwo] at hz
  have hdiv : L ∣ p - 1 := horder ▸ ZMod.orderOf_dvd_card_sub_one hne
  have hodd := hp.eq_two_or_odd.resolve_left (by omega)
  have hdiv2 : 2 ∣ p - 1 := by omega
  obtain ⟨j, hj⟩ := Nat.lcm_dvd hdiv2 hdiv
  exact ⟨j, by omega⟩

/-- The initial progression index is the ceiling of the sieve frontier divided by the stride. -/
theorem first_multiplier_le {E M j : ℕ} (hM : 0 < M) (h : E < M * j + 1) :
    (E + M - 1) / M ≤ j := by
  apply (Nat.div_le_iff_le_mul_add_pred hM).2
  omega

/-- Increasing progression multipliers are bounded by the first consecutive possible values. -/
theorem progression_lower_bound {M first r : ℕ} {j : ℕ → ℕ}
    (hfirst : first ≤ j 0) (hsteps : ∀ i < r, j i < j (i + 1)) :
    (∏ i ∈ Finset.range r, (M * (first + i) + 1)) ≤
      ∏ i ∈ Finset.range r, (M * j i + 1) := by
  have hindex (i : ℕ) (hi : i ≤ r) : first + i ≤ j i := by
    induction i with
    | zero => simpa using hfirst
    | succ i ih =>
      have hprev := ih (by omega)
      have hnext := hsteps i (by omega)
      omega
  apply Finset.prod_le_prod
  intro i hi
  exact Nat.succ_le_succ (Nat.mul_le_mul_left _ (hindex i (Finset.mem_range.mp hi).le))

/-- A presieve factor smaller than the candidate is enough to reject primality. -/
theorem reject_by_proper_divisor {q p : ℕ} (hq : 1 < q) (hlt : q < p) (hd : q ∣ p) :
    ¬ p.Prime := by
  intro hp
  have := (Nat.dvd_prime hp).1 hd
  omega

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

/-- Remove any factors shared with the supplied blockers, one gcd per list entry. -/
def stripFactors (n : ℕ) (blockers : List ℕ) : ℕ :=
  blockers.foldl (fun m b => m / m.gcd b) n

def residual (L : ℕ) (exponents known : List ℕ) : ℕ :=
  stripFactors (2 ^ L - 1) (exponents.map (fun e => 2 ^ e - 1) ++ known)

private theorem prime_dvd_stripFactors {p n : ℕ} {blockers : List ℕ}
    (hp : p.Prime) (hn : p ∣ n) (hblock : ∀ b ∈ blockers, ¬ p ∣ b) :
    p ∣ stripFactors n blockers := by
  induction blockers generalizing n with
  | nil => exact hn
  | cons b bs ih =>
    change p ∣ stripFactors (n / n.gcd b) bs
    apply ih
    · have hd : p ∣ n / n.gcd b * n.gcd b := by
        simpa only [Nat.div_mul_cancel (Nat.gcd_dvd_left n b)] using hn
      exact (hp.dvd_mul.mp hd).resolve_right
        (fun hd' => hblock b (by simp) (hd'.trans (Nat.gcd_dvd_right n b)))
    · exact fun q hq => hblock q (List.mem_cons_of_mem b hq)

/-- No prime of exact order L divides a Mersenne number at a smaller positive exponent. -/
private theorem order_dvd_of_dvd_mersenne {p e : ℕ}
    (h : p ∣ 2 ^ e - 1) : baseOrder p ∣ e := by
  have he' : 1 ≤ (2 : ℕ) ^ e := Nat.one_le_pow _ _ (by decide)
  have hm : (1 : ℕ) ≡ 2 ^ e [MOD p] := Nat.modEq_of_dvd' he' h
  apply orderOf_dvd_of_pow_eq_one
  simpa using (ZMod.natCast_eq_natCast_iff _ _ _).2 hm.symm

theorem order_prime_dvd_residual {p L : ℕ} {exponents known : List ℕ}
    (hp : p.Prime) (ho : baseOrder p = L)
    (hexponents : ∀ e ∈ exponents, 0 < e ∧ e < L)
    (hknown : ∀ q ∈ known, ¬ p ∣ q) :
    p ∣ residual L exponents known := by
  unfold residual
  apply prime_dvd_stripFactors hp
  · have hm : (2 ^ L : ℕ) ≡ 1 [MOD p] := by
      apply (ZMod.natCast_eq_natCast_iff _ _ _).1
      have h := pow_orderOf_eq_one (2 : ZMod p)
      change (2 : ZMod p) ^ baseOrder p = 1 at h
      rw [ho] at h
      simpa using h
    exact hm.symm.dvd'
  · intro b hb hd
    rcases List.mem_append.mp hb with hm | hk
    · obtain ⟨e, he, rfl⟩ := List.mem_map.mp hm
      have ⟨hepos, helt⟩ := hexponents e he
      have hdiv := order_dvd_of_dvd_mersenne hd
      rw [ho] at hdiv
      exact (not_le_of_gt helt) (Nat.le_of_dvd hepos hdiv)
    · exact hknown b hk hd

/-- The independently stripped residual bounds every tuple of unseen exact-order primes. -/
theorem cofactor_excludes {s : Finset ℕ} {L X : ℕ} {exponents known : List ℕ}
    (hexponents : ∀ e ∈ exponents, 0 < e ∧ e < L)
    (hknown : ∀ q ∈ known, 0 < q ∧ q ≤ X)
    (hres : 0 < residual L exponents known)
    (hbound : residual L exponents known < (X + 1) ^ s.card)
    (hNew : ∀ p ∈ s, p.Prime ∧ baseOrder p = L ∧ X < p) : False := by
  have hs : s ⊆ (residual L exponents known).primeFactors := by
    intro p hps
    obtain ⟨hp, ho, hX⟩ := hNew p hps
    refine Nat.mem_primeFactors.mpr ⟨hp, ?_, hres.ne'⟩
    apply order_prime_dvd_residual hp ho hexponents
    intro q hq hd
    exact (not_le_of_gt (lt_of_le_of_lt (hknown q hq).2 hX)) (Nat.le_of_dvd (hknown q hq).1 hd)
  have hdiv : (∏ p ∈ s, p) ∣ residual L exponents known :=
    (Finset.prod_dvd_prod_of_subset _ _ id hs).trans (Nat.prod_primeFactors_dvd _)
  have hmin : (X + 1) ^ s.card ≤ ∏ p ∈ s, p := by
    simpa using (completion_lower_bound (K := 1) fun p hp => (hNew p hp).2.2)
  exact (not_lt_of_ge (hmin.trans (Nat.le_of_dvd hres hdiv))) hbound

/-- A residual of one proves the prime list complete when the supplied factors are prime. -/
theorem factored_contains {p L : ℕ} {exponents known : List ℕ}
    (hp : p.Prime) (ho : baseOrder p = L)
    (hexponents : ∀ e ∈ exponents, 0 < e ∧ e < L)
    (hknown : ∀ q ∈ known, q.Prime)
    (hres : residual L exponents known = 1) : p ∈ known := by
  by_contra hnot
  have hd := order_prime_dvd_residual hp ho hexponents (known := known) ?_
  · rw [hres] at hd
    exact hp.not_dvd_one hd
  · intro q hq h
    exact hnot (((Nat.prime_dvd_prime_iff_eq hp (hknown q hq)).mp h) ▸ hq)

structure LedgerRow where
  period : ℕ
  ceiling : ℕ
  known : List ℕ
  exponents : List ℕ := []

def productCheck (k N : ℕ) (row : LedgerRow) : Bool :=
  decide (row.known.length ≤ k) &&
  row.known.all (fun q => decide (0 < q ∧ q ≤ row.ceiling)) &&
  decide (N < row.known.prod * (row.ceiling + 1) ^ (k - row.known.length))

def cofactorCheck (k : ℕ) (row : LedgerRow) : Bool :=
  let R := residual row.period row.exponents row.known
  decide (0 < row.period ∧ row.known.length < k) &&
  row.exponents.all (fun e => decide (0 < e ∧ e < row.period)) &&
  row.known.all (fun q => decide (0 < q ∧ q ≤ row.ceiling)) &&
  decide (0 < R ∧ R < (row.ceiling + 1) ^ (k - row.known.length))

def factoredCheck (k N : ℕ) (row : LedgerRow) : Bool :=
  decide (0 < row.period ∧ row.known.Nodup) &&
  row.exponents.all (fun e => decide (0 < e ∧ e < row.period)) &&
  decide (residual row.period row.exponents row.known = 1) &&
  (row.known.sublistsLen k).all (fun ps => decide (N < ps.prod))

theorem productCheck_excludes {k N : ℕ} {row : LedgerRow} {s : Finset ℕ}
    (h : productCheck k N row = true) (hcard : s.card = k - row.known.length)
    (habove : ∀ p ∈ s, row.ceiling < p) :
    N < row.known.prod * ∏ p ∈ s, p := by
  simp only [productCheck, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at h
  have hlower := completion_lower_bound (K := row.known.prod) habove
  rw [hcard] at hlower
  exact h.2.trans_le hlower

theorem cofactorCheck_excludes {k : ℕ} {row : LedgerRow} {s : Finset ℕ}
    (h : cofactorCheck k row = true) (hcard : s.card = k - row.known.length)
    (hNew : ∀ p ∈ s, p.Prime ∧ baseOrder p = row.period ∧ row.ceiling < p) : False := by
  simp only [cofactorCheck, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at h
  obtain ⟨⟨⟨_, hexp⟩, hknown⟩, hpos, hbound⟩ := h
  rw [← hcard] at hbound
  exact cofactor_excludes hexp hknown hpos hbound hNew

/-- The factor list is complete if its members are prime. Then every k-prime subset costs more. -/
theorem factoredCheck_excludes {k N : ℕ} {row : LedgerRow} {s : Finset ℕ}
    (h : factoredCheck k N row = true) (hknown : ∀ p ∈ row.known, p.Prime)
    (hcard : s.card = k) (hprime : ∀ p ∈ s, p.Prime ∧ baseOrder p = row.period) :
    N < ∏ p ∈ s, p := by
  classical
  simp only [factoredCheck, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true] at h
  obtain ⟨⟨⟨⟨_, hnd⟩, hexp⟩, hres⟩, hbound⟩ := h
  let ps := row.known.filter (· ∈ s)
  have hps : ps.toFinset = s := by
    ext p
    simp only [ps, List.mem_toFinset, List.mem_filter, decide_eq_true_eq]
    exact ⟨And.right, fun hp =>
      ⟨factored_contains (hprime p hp).1 (hprime p hp).2 hexp hknown hres, hp⟩⟩
  have hsub : List.Sublist ps row.known := List.filter_sublist
  have hnodup := hnd.sublist hsub
  have hlen : ps.length = k := by rw [← List.toFinset_card_of_nodup hnodup, hps, hcard]
  have hb := hbound ps (List.mem_sublistsLen.mpr ⟨hsub, hlen⟩)
  rw [← hps, List.prod_toFinset _ hnodup, List.map_id']
  exact hb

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
  obtain ⟨j, hj⟩ := prime_progression hp (by omega) ho
  have heq : p = 369636 * j + 1 := by simpa only [show Nat.lcm 2 369636 = 369636 by decide] using hj
  refine ⟨j, heq, ?_⟩
  exact exceptional_interval (by simpa only [← heq] using hlo)
    (by simpa only [← heq] using hhi)

end A353409
