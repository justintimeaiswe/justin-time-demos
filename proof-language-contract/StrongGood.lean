def clampBroken (_limit x : Nat) : Nat := x + 1
def clampGood (limit x : Nat) : Nat := min limit x

theorem clampGood_le (limit x : Nat) : clampGood limit x ≤ limit := by
  unfold clampGood
  exact Nat.min_le_left limit x

theorem clampGood_eq_of_le {limit x : Nat} (h : x ≤ limit) : clampGood limit x = x := by
  unfold clampGood
  exact Nat.min_eq_right h
