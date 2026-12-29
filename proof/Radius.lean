/-
  Identities for finite geometric bounds used by Skyharmonic.
  These lemmas do not assume that acoustic samples were classified correctly.
  The real inequality additionally uses nonnegative weights.
-/
import Std

namespace Radius
open Lean.Grind
variable {R : Type} [CommRing R]

def sq (x y u v : R) : R := (x-u)^2 + (y-v)^2

-- Combining a mean and variance with a new observation.
theorem step (a b x y u v L g : R) :
    (1-g)*(L + sq a b u v) + g * sq x y u v =
      (1-g)*(L + g * sq a b x y) + sq (a+g*(x-a)) (b+g*(y-b)) u v := by
  unfold sq
  grind

-- Moment identity with denominators cleared. The weight total is s.
theorem support (x y z w t h a b c p q u v s : R)
    (hc : a+b+c=s) (hx : a*x+b*z+c*t=s*p) (hy : a*y+b*w+c*h=s*q) :
    a * sq x y u v + b * sq z w u v + c * sq t h u v =
      a * sq x y p q + b * sq z w p q + c * sq t h p q + s * sq p q u v := by
  unfold sq
  grind

theorem boundary (x y z w t h a b c p q u v s r : R)
    (hc : a+b+c=s) (hx : a*x+b*z+c*t=s*p) (hy : a*y+b*w+c*h=s*q)
    (ha : sq x y p q=r) (hb : sq z w p q=r) (hd : sq t h p q=r) :
    a * sq x y u v + b * sq z w u v + c * sq t h u v = s * (r + sq p q u v) := by
  rw [support x y z w t h a b c p q u v s hc hx hy,ha,hb,hd]
  grind

-- A 52-unit disc is necessary although every pair is at most 96 units
-- apart. Physical units here are 20000 / 4096 metres.
theorem obstruction (u v : R) :
    10 * sq 52 0 u v + 13 * sq (-20) 48 u v + 13 * sq (-20) (-48) u v =
      36 * (2704 + sq 0 0 u v) := by
  apply boundary <;> try unfold sq
  all_goals grind

end Radius
