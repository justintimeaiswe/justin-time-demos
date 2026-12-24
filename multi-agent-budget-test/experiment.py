#!/usr/bin/env python3
"""Three-arm budget-matching experiment. Local model only, $0.
A single call (320 cap) | B planner/worker/reviewer separate contexts (160+320+320)
C same roles as sequential turns in one context (160+320+320). Deterministic scoring.
"""
import json, re, subprocess, sys, urllib.request, hashlib, os, time

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "http://127.0.0.1:8911/v1/chat/completions"

CODE_TASKS = [
 ("code-1", "Write a Python function `merge_ranges(ranges)` that takes a list of [start, end] integer ranges and returns a sorted list of merged non-overlapping ranges. Ranges that touch at an endpoint merge. Return only a python code block.",
  [("merge_ranges([[1,3],[2,6],[8,10]])", [[1,6],[8,10]]),
   ("merge_ranges([[1,4],[4,5]])", [[1,5]]),
   ("merge_ranges([])", []),
   ("merge_ranges([[5,7],[1,2],[2,4]])", [[1,4],[5,7]])]),
 ("code-2", "Write a Python function `second_largest(nums)` that returns the second largest distinct value in a list of ints, or None if there are fewer than two distinct values. Return only a python code block.",
  [("second_largest([3,1,4,4,2])", 3), ("second_largest([7,7,7])", None),
   ("second_largest([-1,-5,-3])", -3), ("second_largest([10,9])", 9)]),
 ("code-3", "Write a Python function `count_vowel_groups(s)` that counts groups of consecutive vowels (a e i o u, case-insensitive) in a string. Example: 'beautiful' has 3 groups. Return only a python code block.",
  [("count_vowel_groups('beautiful')", 3), ("count_vowel_groups('xyz')", 0),
   ("count_vowel_groups('AeIoU')", 1), ("count_vowel_groups('queueing')", 1),
   ("count_vowel_groups('a e i')", 3)]),
 ("code-4", "Write a Python function `rotate_left(lst, k)` that returns a new list rotated left by k positions. k may be larger than the list length or negative. Empty list returns empty list. Return only a python code block.",
  [("rotate_left([1,2,3,4], 1)", [2,3,4,1]), ("rotate_left([1,2,3], 5)", [3,1,2]),
   ("rotate_left([1,2,3], -1)", [3,1,2]), ("rotate_left([], 3)", [])]),
 ("code-5", "Write a Python function `is_balanced(s)` that returns True if brackets (), [], {} in the string are correctly matched and nested, ignoring other characters. Return only a python code block.",
  [("is_balanced('a(b[c]d)e')", True), ("is_balanced('([)]')", False),
   ("is_balanced('')", True), ("is_balanced('(((')", False), ("is_balanced('}{')", False)]),
 ("code-6", "Write a Python function `sum_digits_until_one(n)` that repeatedly sums the decimal digits of a non-negative int until one digit remains, and returns it. Example: 9875 -> 9+8+7+5=29 -> 11 -> 2. Return only a python code block.",
  [("sum_digits_until_one(9875)", 2), ("sum_digits_until_one(0)", 0),
   ("sum_digits_until_one(999999)", 9), ("sum_digits_until_one(12345)", 6)]),
]
MATH_TASKS = [
 ("math-1", "A train travels 180 km in 2.5 hours, then 90 km in 1 hour. What is its average speed in km/h for the whole trip? End with a line: FINAL: <number>", 270/3.5),
 ("math-2", "A jacket costs 80 dollars after a 20 percent discount. What was the original price in dollars? End with a line: FINAL: <number>", 100),
 ("math-3", "How many integers from 1 to 200 inclusive are divisible by 3 or by 5? End with a line: FINAL: <number>", 66+40-13),
 ("math-4", "A rectangle has perimeter 46 and area 120. What is the length of its longer side? End with a line: FINAL: <number>", 15),
 ("math-5", "Five workers build a wall in 12 days. Assuming the same rate, how many days do 8 workers take? End with a line: FINAL: <number>", 7.5),
 ("math-6", "A sequence starts 3, 7, 13, 21, 31. Each term adds an even number that grows by 2. What is the 8th term? End with a line: FINAL: <number>", 73),
]
TASKS = [("code",)+t for t in CODE_TASKS] + [("math",)+t for t in MATH_TASKS]

def chat(messages, cap, seed):
    body = json.dumps({"model": "qwen", "messages": messages, "max_tokens": cap,
                       "temperature": 0.7, "seed": seed}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        d = json.load(r)
    u = d["usage"]
    return d["choices"][0]["message"]["content"], u["prompt_tokens"], u["completion_tokens"]

def score(kind, answer, tests):
    if kind == "math":
        m = re.findall(r"FINAL:\s*(-?[\d.]+)", answer)
        if not m: return False
        try: return abs(float(m[-1]) - tests) < 0.01
        except ValueError: return False
    blocks = re.findall(r"```(?:python)?\n(.*?)```", answer, re.S)
    code = blocks[-1] if blocks else answer
    ns = {}
    try:
        exec(code, ns)
        for expr, want in tests:
            if eval(expr, ns) != want: return False
        return True
    except Exception:
        return False

SYS = "You are a careful engineer. Be concise."
def run_arm(arm, kind, tid, prompt, tests, seed):
    calls = []
    if arm == "A":
        ans, p, c = chat([{"role":"system","content":SYS},{"role":"user","content":prompt}], 320, seed)
        calls.append((p,c)); final = ans
    elif arm == "B":
        plan, p, c = chat([{"role":"system","content":SYS},
            {"role":"user","content":f"You are the planner. Give a short plan (max 5 lines) for this task. Do not solve it.\n\n{prompt}"}], 160, seed)
        calls.append((p,c))
        work, p, c = chat([{"role":"system","content":SYS},
            {"role":"user","content":f"You are the worker. Follow this plan and produce the final answer.\n\nPlan:\n{plan}\n\nTask:\n{prompt}"}], 320, seed+1)
        calls.append((p,c))
        final, p, c = chat([{"role":"system","content":SYS},
            {"role":"user","content":f"You are the reviewer. Check this answer against the task, fix any error, and output only the corrected final answer in the same format.\n\nTask:\n{prompt}\n\nAnswer:\n{work}"}], 320, seed+2)
        calls.append((p,c))
    else:  # C sequential, one context
        msgs = [{"role":"system","content":SYS},
                {"role":"user","content":f"First, as planner, give a short plan (max 5 lines) for this task. Do not solve it yet.\n\n{prompt}"}]
        plan, p, c = chat(msgs, 160, seed); calls.append((p,c))
        msgs += [{"role":"assistant","content":plan},
                 {"role":"user","content":"Now as worker, follow your plan and produce the final answer."}]
        work, p, c = chat(msgs, 320, seed+1); calls.append((p,c))
        msgs += [{"role":"assistant","content":work},
                 {"role":"user","content":"Now as reviewer, check your answer against the task, fix any error, and output only the corrected final answer in the same format."}]
        final, p, c = chat(msgs, 320, seed+2); calls.append((p,c))
    return {"task": tid, "arm": arm, "correct": score(kind, final, tests),
            "prompt_tokens": sum(x[0] for x in calls),
            "completion_tokens": sum(x[1] for x in calls),
            "total_tokens": sum(x[0]+x[1] for x in calls),
            "answer_tail": final[-300:]}

def main():
    pre = open(os.path.join(HERE, "preregistration.md")).read()
    print("================ preregistration ================")
    print(pre)
    print("preregistration sha256:", hashlib.sha256(pre.encode()).hexdigest())
    print()
    print("================ experiment ================")
    print("model: Qwen2.5-1.5B-Instruct Q4_K_M (local llama.cpp, $0)  temp 0.7  fixed seeds")
    print("A single call cap320 | B team planner/worker/reviewer separate contexts cap160+320+320 | C same roles, one context, same caps")
    results = []
    for i, (kind, tid, prompt, tests) in enumerate(TASKS):
        for arm in "ABC":
            t0 = time.time()
            r = run_arm(arm, kind, tid, prompt, tests, seed=4200+i*10)
            r["seconds"] = round(time.time()-t0, 1)
            results.append(r)
            print(f"{tid:8s} arm {arm}  {'PASS' if r['correct'] else 'fail'}  "
                  f"prompt={r['prompt_tokens']:5d} gen={r['completion_tokens']:4d} total={r['total_tokens']:5d}  {r['seconds']}s", flush=True)
    print()
    print("================ summary ================")
    summary = {}
    for arm in "ABC":
        rs = [r for r in results if r["arm"] == arm]
        s = {"correct": sum(r["correct"] for r in rs), "of": len(rs),
             "prompt_tokens": sum(r["prompt_tokens"] for r in rs),
             "completion_tokens": sum(r["completion_tokens"] for r in rs),
             "total_tokens": sum(r["total_tokens"] for r in rs),
             "seconds": round(sum(r["seconds"] for r in rs),1)}
        summary[arm] = s
        print(f"arm {arm}: {s['correct']}/{s['of']} correct   gen={s['completion_tokens']}  prompt={s['prompt_tokens']}  total={s['total_tokens']}  time={s['seconds']}s")
    a, b, c = summary["A"], summary["B"], summary["C"]
    print(f"team vs single: {b['correct']-a['correct']:+d} tasks, {b['completion_tokens']/max(a['completion_tokens'],1):.2f}x generated tokens, {b['total_tokens']/max(a['total_tokens'],1):.2f}x total tokens")
    print(f"sequential vs team: {c['correct']-b['correct']:+d} tasks at matched generated-token cap (800 vs 800)")
    json.dump({"summary": summary, "results": results}, open(os.path.join(HERE,"results.json"),"w"), indent=1)
    print("wrote results.json")

if __name__ == "__main__":
    main()
