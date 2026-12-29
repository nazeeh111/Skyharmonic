/-
The squared-range part of the argument in docs/geometry.md.
Only the Lean 4.36.0 standard library is needed. Heights are constant.
This file does not assume a sampled tone uniquely specifies a range.
-/
import Std

namespace FlightGeometry
open Lean.Grind
variable {R : Type} [CommRing R]

def rangeSq (ox oy vx vy h x y t : R) : R :=
  (ox + vx*t - x)^2 + (oy + vy*t - y)^2 + h^2

def translated (ox oy vx vy h px py qx qy T : R) : Prop :=
  ∀ t, rangeSq ox oy vx vy h qx qy (t+T) = rangeSq ox oy vx vy h px py t

def along (vx vy px py qx qy T : R) : R :=
  vx * (T*vx - (qx-px)) + vy * (T*vy - (qy-py))

def across (ox oy vx vy px py qx qy T : R) : R :=
  (2*ox-px-qx) * (T*vx - (qx-px)) + (2*oy-py-qy) * (T*vy - (qy-py))

theorem difference (ox oy vx vy h px py qx qy T t : R) :
    rangeSq ox oy vx vy h qx qy (t+T) - rangeSq ox oy vx vy h px py t =
      across ox oy vx vy px py qx qy T + (2*t+T)*along vx vy px py qx qy T := by
  unfold rangeSq across along
  grind

theorem sufficient (ox oy vx vy h px py qx qy T : R)
    (ha : along vx vy px py qx qy T = 0)
    (hc : across ox oy vx vy px py qx qy T = 0) :
    translated ox oy vx vy h px py qx qy T := by
  intro t
  have d := difference ox oy vx vy h px py qx qy T t
  rw [ha, hc] at d
  grind

variable [NoNatZeroDivisors R]

theorem criterion (ox oy vx vy h px py qx qy T : R) :
    translated ox oy vx vy h px py qx qy T ↔
      along vx vy px py qx qy T = 0 ∧ across ox oy vx vy px py qx qy T = 0 := by
  constructor
  · intro f
    have h₀ := difference ox oy vx vy h px py qx qy T 0
    have h₁ := difference ox oy vx vy h px py qx qy T 1
    rw [f 0] at h₀
    rw [f 1] at h₁
    grind
  · rintro ⟨a, b⟩
    exact sufficient _ _ _ _ _ _ _ _ _ _ a b

theorem circle (vx vy wx wy : R) :
    (2*vx-wx)^2 + (2*vy-wy)^2 = wx^2 + wy^2 ↔
      vx * (vx-wx) + vy * (vy-wy) = 0 := by
  grind

-- The algebraic step after Rolle's theorem. State cancellation explicitly
-- so this lemma only needs the ordered-field property actually used here.
theorem shapes
    (cancel : ∀ a b x : R, a ≠ b → (a-b)*x = 0 → x = 0)
    (i j k u v r s m : R) (ij : i ≠ j) (ik : i ≠ k) (jk : j ≠ k)
    (hi : (i-u)^2 + r = m * ((i-v)^2 + s))
    (hj : (j-u)^2 + r = m * ((j-v)^2 + s))
    (hk : (k-u)^2 + r = m * ((k-v)^2 + s)) :
    m = 1 ∧ u = v ∧ r = s := by
  have first : (i+j)*(1-m) - 2*u + 2*m*v = 0 := by
    apply cancel i j _ ij
    grind
  have second : (i+k)*(1-m) - 2*u + 2*m*v = 0 := by
    apply cancel i k _ ik
    grind
  have third : 1-m = 0 := by
    apply cancel j k _ jk
    grind
  grind

-- Units in these two theorems are eighths of a metre and seconds.
-- Each origin and reference instant is at the path crossing.
omit [NoNatZeroDivisors R] in
theorem twins (h₁ h₂ h₃ : R) :
    translated 0 0 625 0 h₁ (-11250) (-11250) 11250 11250 36 ∧
    translated 0 0 0 625 h₂ (-11250) (-11250) 11250 11250 36 ∧
    translated 0 0 625 625 h₃ (-11250) (-11250) 11250 11250 36 := by
  refine ⟨?_, ?_, ?_⟩
  all_goals apply sufficient <;> (first | unfold along | unfold across) <;> grind

theorem turned (h₁ h₂ h₃ px py qx qy T : R)
    (a : translated 0 0 625 0 h₁ px py qx qy T)
    (b : translated 0 0 0 625 h₂ px py qx qy T)
    (c : translated 0 0 (-625) 625 h₃ px py qx qy T) :
    px = qx ∧ py = qy ∧ T = 0 := by
  rw [criterion] at a b c
  unfold along at a b c
  grind

end FlightGeometry
