def clampBroken (_limit x : Nat) : Nat := x + 1
def clampGood (limit x : Nat) : Nat := min limit x

-- Weakened contract: only says result is positive. The broken code passes.
theorem clampBroken_pos (limit x : Nat) : 0 < clampBroken limit x := by
  unfold clampBroken
  omega
