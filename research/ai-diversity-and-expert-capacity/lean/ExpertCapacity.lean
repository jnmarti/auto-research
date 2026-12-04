import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

namespace ExpertCapacity

noncomputable def gate (p d k : ℝ) : ℝ := 1 - p - d / 2 + min d k

theorem gate_increases (p d₁ d₂ k : ℝ) (h : d₁ < d₂)
    (hk : d₂ ≤ k) : gate p d₁ k < gate p d₂ k := by
  have h₁ : d₁ ≤ k := le_trans (le_of_lt h) hk
  simp only [gate, min_eq_left h₁, min_eq_left hk]
  linarith

theorem gate_decreases (p d₁ d₂ k : ℝ) (h : d₁ < d₂)
    (hk : k ≤ d₁) : gate p d₂ k < gate p d₁ k := by
  have h₂ : k ≤ d₂ := le_trans hk (le_of_lt h)
  simp only [gate, min_eq_right hk, min_eq_right h₂]
  linarith

theorem gate_peak (p d k u : ℝ) (hd : d ≤ u) :
    gate p d k ≤ gate p (min k u) k := by
  by_cases hku : k ≤ u
  · rw [min_eq_left hku]
    by_cases hdk : d ≤ k
    · simp only [gate, min_eq_left hdk, min_self]
      linarith
    · have hkd : k ≤ d := le_of_not_ge hdk
      simp only [gate, min_eq_right hkd, min_self]
      linarith
  · have huk : u ≤ k := le_of_not_ge hku
    have hdk : d ≤ k := le_trans hd huk
    rw [min_eq_right huk]
    simp only [gate, min_eq_left hdk, min_eq_left huk]
    linarith

def gateW (B beta v d k : ℝ) : ℝ := B - beta*d + v*min d k

theorem gate_welfare_congested (B beta v d₁ d₂ k : ℝ)
    (h₁ : k ≤ d₁) (h₂ : d₁ ≤ d₂) :
    gateW B beta v d₂ k - gateW B beta v d₁ k = -beta*(d₂-d₁) := by
  have hk : k ≤ d₂ := le_trans h₁ h₂
  simp only [gateW, min_eq_right hk, min_eq_right h₁]
  ring

noncomputable def fallback (p d k : ℝ) : ℝ := 1-p+min d k/2

theorem fallback_monotone (p d₁ d₂ k : ℝ) (hd : d₁ ≤ d₂) :
    fallback p d₁ k ≤ fallback p d₂ k := by
  have hm : min d₁ k ≤ min d₂ k := min_le_min hd (le_refl k)
  unfold fallback
  linarith

-- The three branches of the maximized Lagrangian in Proposition 2.
def envelope (B beta t d : ℝ) : ℝ :=
  let M := max (max 0 beta) t
  max (M*d) (max (B+(M-beta)*d) (t+(M-t)*d))

theorem envelope_monotone (B beta t d₁ d₂ : ℝ) (hd : d₁ ≤ d₂) :
    envelope B beta t d₁ ≤ envelope B beta t d₂ := by
  let M := max (max (0 : ℝ) beta) t
  have h0 : 0 ≤ M := le_trans (le_max_left 0 beta) (le_max_left (max 0 beta) t)
  have hb : beta ≤ M := le_trans (le_max_right 0 beta) (le_max_left (max 0 beta) t)
  have ht : t ≤ M := le_max_right (max 0 beta) t
  have hA := mul_le_mul_of_nonneg_left hd h0
  have hB := mul_le_mul_of_nonneg_left hd (sub_nonneg.mpr hb)
  have hT := mul_le_mul_of_nonneg_left hd (sub_nonneg.mpr ht)
  change max (M*d₁) (max (B+(M-beta)*d₁) (t+(M-t)*d₁)) ≤
    max (M*d₂) (max (B+(M-beta)*d₂) (t+(M-t)*d₂))
  exact max_le_max hA (max_le_max (add_le_add_left hB B) (add_le_add_left hT t))

-- Conditional on either true label, preserve each agreement and retain a
-- fraction r of ordered disagreements. Split the rest equally across agreements.
theorem garbled_report_masses (p d r : ℝ) :
    (1 - p - d / 2) + (1 - r) * d / 2 = 1 - p - (r * d) / 2 ∧
    (p - d / 2) + (1 - r) * d / 2 = p - (r * d) / 2 ∧
    r * (d / 2) = (r * d) / 2 := by
  constructor
  · ring
  constructor <;> ring

-- Weighted lottery versus allocating all slots to high-gain referrals.
theorem priority_beats_lottery (k high low x y : ℝ)
    (hk : 0 < k) (hg : low < high) (hy : 0 < y) (hD : 0 < x+y) :
    k*((high*x+low*y)/(x+y)) < k*high := by
  have hprod : 0 < (high-low)*y := mul_pos (sub_pos.mpr hg) hy
  have hnum : high*x+low*y < high*(x+y) := by nlinarith
  have hratio : (high*x+low*y)/(x+y) < high := (div_lt_iff₀ hD).2 hnum
  exact mul_lt_mul_of_pos_left hratio hk

-- Cross-multiplied finite-change externality: exact, not just differential.
theorem lottery_displacement_identity (g S D delta : ℝ) :
    (S+g*delta)*D-S*(D+delta) = delta*(g*D-S) := by ring

theorem table_one_outputs : gate (1/10) (4/100) (6/100) = 92/100 ∧
    gate (1/10) (6/100) (6/100) = 93/100 ∧
    gate (1/10) (14/100) (6/100) = 89/100 := by
  norm_num [gate, min_def]

end ExpertCapacity
