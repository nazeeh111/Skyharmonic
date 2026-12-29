import FlightGeometry

open FlightGeometry Lean.Grind
variable {R : Type} [CommRing R] [NoNatZeroDivisors R]

-- A downstream consumer states the physical comparisons without using
-- the translated, along or across predicates in its expected type.
omit [NoNatZeroDivisors R] in
example (a b c t : R) :
    rangeSq 0 0 625 0 a 11250 11250 (t+36) = rangeSq 0 0 625 0 a (-11250) (-11250) t ∧
    rangeSq 0 0 0 625 b 11250 11250 (t+36) = rangeSq 0 0 0 625 b (-11250) (-11250) t ∧
    rangeSq 0 0 625 625 c 11250 11250 (t+36) = rangeSq 0 0 625 625 c (-11250) (-11250) t :=
  ⟨(twins a b c).1 t, (twins a b c).2.1 t, (twins a b c).2.2 t⟩

example (a b c px py qx qy T : R)
    (f : ∀ t, rangeSq 0 0 625 0 a qx qy (t+T) = rangeSq 0 0 625 0 a px py t)
    (g : ∀ t, rangeSq 0 0 0 625 b qx qy (t+T) = rangeSq 0 0 0 625 b px py t)
    (h : ∀ t, rangeSq 0 0 (-625) 625 c qx qy (t+T) = rangeSq 0 0 (-625) 625 c px py t) :
    px = qx ∧ py = qy ∧ T = 0 :=
  turned a b c px py qx qy T f g h

#print axioms FlightGeometry.difference
#print axioms FlightGeometry.sufficient
#print axioms FlightGeometry.criterion
#print axioms FlightGeometry.circle
#print axioms FlightGeometry.shapes
#print axioms FlightGeometry.twins
#print axioms FlightGeometry.turned
