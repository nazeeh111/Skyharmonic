import Radius

open Lean.Grind
variable {R : Type} [CommRing R]

example (x y : R) :
    10*((52-x)^2 + (0-y)^2) +
    13*((-20-x)^2 + (48-y)^2) +
    13*((-20-x)^2 + (-48-y)^2) =
    36*(2704 + ((0-x)^2 + (0-y)^2)) :=
  Radius.obstruction x y

example (u v x y a b g : R) :
    (1-g)*Radius.sq a b u v + g*Radius.sq x y u v =
      g*(1-g)*Radius.sq a b x y + Radius.sq (a+g*(x-a)) (b+g*(y-b)) u v := by
  have h := Radius.step a b x y u v 0 g
  grind

#print axioms Radius.step
#print axioms Radius.support
#print axioms Radius.boundary
#print axioms Radius.obstruction
