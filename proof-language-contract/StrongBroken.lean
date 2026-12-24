def clampBroken (_limit x : Nat) : Nat := x + 1
def clampGood (limit x : Nat) : Nat := min limit x

theorem clampBroken_le (limit x : Nat) : clampBroken limit x ≤ limit := by
  unfold clampBroken
  omega
