import Mathlib.Data.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! The common-policy proposition. True is the lottery; false is the sure amount.
The row is observed and the same prior applies to each row. Margins already
encode the scored certainty-equivalent differences, not observed utility. -/

open scoped BigOperators

namespace LLMRiskCommonPolicy

noncomputable section

def lotteryLoss (d : ℝ) : ℝ := max (-d) 0
def sureLoss (d : ℝ) : ℝ := max d 0

def weightedLoss (p x y : ℝ) : Bool → ℝ
  | true => p * lotteryLoss x + (1 - p) * lotteryLoss y
  | false => p * sureLoss x + (1 - p) * sureLoss y

def bestAction (p x y : ℝ) : Bool := decide (0 ≤ p * x + (1 - p) * y)

def conflict (x y : ℝ) : Prop := (0 < x ∧ y < 0) ∨ (x < 0 ∧ 0 < y)

local instance (x y : ℝ) : Decidable (conflict x y) := by
  unfold conflict
  infer_instance

def rowFloor (p x y : ℝ) : ℝ :=
  if conflict x y then min (p * |x|) ((1 - p) * |y|) else 0

theorem conflict_iff_mul_neg (x y : ℝ) : conflict x y ↔ x * y < 0 := by
  rw [mul_neg_iff]
  unfold conflict
  constructor <;> intro h <;> rcases h with h | h <;>
    first | exact Or.inl h | exact Or.inr h

theorem sure_sub_lottery (d : ℝ) : sureLoss d - lotteryLoss d = d := by
  rcases le_total d 0 with h | h
  · simp [sureLoss, lotteryLoss, max_eq_right h, max_eq_left (neg_nonneg.mpr h)]
  · simp [sureLoss, lotteryLoss, max_eq_left h, max_eq_right (neg_nonpos.mpr h)]

theorem weighted_difference (p x y : ℝ) :
    weightedLoss p x y false - weightedLoss p x y true = p*x + (1-p)*y := by
  change p * sureLoss x + (1-p) * sureLoss y -
    (p * lotteryLoss x + (1-p) * lotteryLoss y) = _
  calc
    _ = p * (sureLoss x - lotteryLoss x) +
        (1-p) * (sureLoss y - lotteryLoss y) := by ring
    _ = _ := by rw [sure_sub_lottery, sure_sub_lottery]

theorem bestAction_min (p x y : ℝ) :
    weightedLoss p x y (bestAction p x y) =
      min (weightedLoss p x y false) (weightedLoss p x y true) := by
  have hdiff := weighted_difference p x y
  by_cases h : 0 ≤ p*x + (1-p)*y
  · have ht : weightedLoss p x y true ≤ weightedLoss p x y false := by linarith
    simp [bestAction, h, min_eq_right ht]
  · have hf : weightedLoss p x y false ≤ weightedLoss p x y true := by linarith
    simp [bestAction, h, min_eq_left hf]

theorem bestAction_optimal (p x y : ℝ) (a : Bool) :
    weightedLoss p x y (bestAction p x y) ≤ weightedLoss p x y a := by
  rw [bestAction_min]
  cases a
  · exact min_le_left _ _
  · exact min_le_right _ _

theorem randomized_not_better (p x y q : ℝ) (hq0 : 0 ≤ q) (hq1 : q ≤ 1) :
    weightedLoss p x y (bestAction p x y) ≤
      q * weightedLoss p x y true + (1-q) * weightedLoss p x y false := by
  have h₁ := mul_le_mul_of_nonneg_left (bestAction_optimal p x y true) hq0
  have h₂ := mul_le_mul_of_nonneg_left (bestAction_optimal p x y false)
    (sub_nonneg.mpr hq1)
  calc
    _ = q * weightedLoss p x y (bestAction p x y) +
        (1-q) * weightedLoss p x y (bestAction p x y) := by ring
    _ ≤ _ := add_le_add h₁ h₂

theorem attain_rowFloor (p x y : ℝ) (hp0 : 0 ≤ p) (hp1 : p ≤ 1) :
    weightedLoss p x y (bestAction p x y) = rowFloor p x y := by
  rw [bestAction_min]
  have hp' : 0 ≤ 1 - p := sub_nonneg.mpr hp1
  rcases lt_trichotomy x 0 with hx | rfl | hx
  · rcases lt_or_ge 0 y with hy | hy
    · have hc : conflict x y := Or.inr ⟨hx, hy⟩
      simp [rowFloor, hc, weightedLoss, sureLoss, lotteryLoss,
        abs_of_neg hx, abs_of_pos hy, max_eq_right hx.le, max_eq_left hy.le,
        max_eq_left (neg_nonneg.mpr hx.le), max_eq_right (neg_nonpos.mpr hy.le),
        min_comm]
    · have hc : ¬ conflict x y := by
        intro h
        rcases h with ⟨a, _⟩ | ⟨_, b⟩
        · exact (not_lt_of_ge hx.le) a
        · exact (not_lt_of_ge hy) b
      have hn : 0 ≤ p * lotteryLoss x + (1-p) * lotteryLoss y :=
        add_nonneg (mul_nonneg hp0 (le_max_right _ _))
          (mul_nonneg hp' (le_max_right _ _))
      simp [rowFloor, hc, weightedLoss, sureLoss, max_eq_right hx.le,
        max_eq_right hy, min_eq_left hn]
  · rcases le_total y 0 with hy | hy
    · have hn : 0 ≤ (1-p) * lotteryLoss y :=
        mul_nonneg hp' (le_max_right _ _)
      simp [rowFloor, conflict, weightedLoss, sureLoss, lotteryLoss,
        max_eq_right hy, min_eq_left (show 0 ≤ (1-p) * max (-y) 0 from hn)]
    · have hn : 0 ≤ (1-p) * sureLoss y :=
        mul_nonneg hp' (le_max_right _ _)
      simp [rowFloor, conflict, weightedLoss, sureLoss, lotteryLoss,
        max_eq_right (neg_nonpos.mpr hy),
        min_eq_right (show 0 ≤ (1-p) * max y 0 from hn)]
  · rcases lt_or_ge y 0 with hy | hy
    · have hc : conflict x y := Or.inl ⟨hx, hy⟩
      simp [rowFloor, hc, weightedLoss, sureLoss, lotteryLoss,
        abs_of_pos hx, abs_of_neg hy, max_eq_left hx.le, max_eq_right hy.le,
        max_eq_right (neg_nonpos.mpr hx.le), max_eq_left (neg_nonneg.mpr hy.le)]
    · have hc : ¬ conflict x y := by
        intro h
        rcases h with ⟨_, b⟩ | ⟨a, _⟩
        · exact (not_lt_of_ge hy) b
        · exact (not_lt_of_ge hx.le) a
      have hn : 0 ≤ p * sureLoss x + (1-p) * sureLoss y :=
        add_nonneg (mul_nonneg hp0 (le_max_right _ _))
          (mul_nonneg hp' (le_max_right _ _))
      simp [rowFloor, hc, weightedLoss, lotteryLoss,
        max_eq_right (neg_nonpos.mpr hx.le), max_eq_right (neg_nonpos.mpr hy),
        min_eq_right hn]

def meanLoss {n : ℕ} (p : ℝ) (x y : Fin n → ℝ) (policy : Fin n → Bool) : ℝ :=
  (∑ k, weightedLoss p (x k) (y k) (policy k)) / (n : ℝ)

theorem finite_menu_floor {n : ℕ} (hn : 0 < n) (p : ℝ) (hp0 : 0 ≤ p)
    (hp1 : p ≤ 1) (x y : Fin n → ℝ) :
    meanLoss p x y (fun k => bestAction p (x k) (y k)) =
      (∑ k, rowFloor p (x k) (y k)) / (n : ℝ) ∧
    ∀ policy, (∑ k, rowFloor p (x k) (y k)) / (n : ℝ) ≤ meanLoss p x y policy := by
  have hval : (∑ k, weightedLoss p (x k) (y k) (bestAction p (x k) (y k))) =
      ∑ k, rowFloor p (x k) (y k) :=
    Finset.sum_congr rfl (fun k _ => attain_rowFloor p (x k) (y k) hp0 hp1)
  refine ⟨congrArg (fun v : ℝ => v / (n : ℝ)) hval, ?_⟩
  intro policy
  have hn' : 0 ≤ (n : ℝ) := by exact_mod_cast hn.le
  apply div_le_div_of_nonneg_right _ hn'
  rw [← hval]
  exact Finset.sum_le_sum (fun k _ => bestAction_optimal p (x k) (y k) (policy k))

def unitMargin (d : ℝ) : ℝ := if 0 < d then 1 else -1

theorem unitMargin_rowFloor (p x y : ℝ) (hx : x ≠ 0) (hy : y ≠ 0) :
    rowFloor p (unitMargin x) (unitMargin y) =
      if conflict x y then min p (1-p) else 0 := by
  by_cases hx' : 0 < x <;> by_cases hy' : 0 < y
  · simp [rowFloor, unitMargin, conflict, hx', hy', not_lt_of_ge hx'.le,
      not_lt_of_ge hy'.le]
  · have hny : y < 0 := lt_of_le_of_ne (le_of_not_gt hy') hy
    simp [rowFloor, unitMargin, conflict, hx', hy', hny, not_lt_of_ge hx'.le]
  · have hnx : x < 0 := lt_of_le_of_ne (le_of_not_gt hx') hx
    simp [rowFloor, unitMargin, conflict, hx', hy', hnx, not_lt_of_ge hy'.le]
  · simp [rowFloor, unitMargin, conflict, hx', hy']

theorem disagreement_row (d : ℝ) (h : d ≠ 0) (a : Bool) :
    (if a then lotteryLoss (unitMargin d) else sureLoss (unitMargin d)) =
      if (a = true ∧ d < 0) ∨ (a = false ∧ 0 < d) then 1 else 0 := by
  by_cases hd : 0 < d
  · cases a <;> simp [lotteryLoss, sureLoss, unitMargin, hd, not_lt_of_ge hd.le]
  · have hneg : d < 0 := lt_of_le_of_ne (le_of_not_gt hd) h
    cases a <;> simp [lotteryLoss, sureLoss, unitMargin, hd, hneg]

theorem finite_disagreement_floor {n : ℕ} (hn : 0 < n) (p : ℝ) (hp0 : 0 ≤ p)
    (hp1 : p ≤ 1) (x y : Fin n → ℝ) (hx : ∀ k, x k ≠ 0) (hy : ∀ k, y k ≠ 0) :
    let X := fun k => unitMargin (x k)
    let Y := fun k => unitMargin (y k)
    let floor := (∑ k : Fin n, if conflict (x k) (y k) then min p (1-p) else 0) / (n : ℝ)
    meanLoss p X Y (fun k => bestAction p (X k) (Y k)) = floor ∧
      ∀ policy, floor ≤ meanLoss p X Y policy := by
  dsimp
  have h := finite_menu_floor hn p hp0 hp1 (fun k => unitMargin (x k))
    (fun k => unitMargin (y k))
  have e : (∑ k : Fin n, rowFloor p (unitMargin (x k)) (unitMargin (y k))) =
      ∑ k : Fin n, if conflict (x k) (y k) then min p (1-p) else 0 :=
    Finset.sum_congr rfl (fun k _ => unitMargin_rowFloor p (x k) (y k) (hx k) (hy k))
  rw [e] at h
  exact h

end
end LLMRiskCommonPolicy
