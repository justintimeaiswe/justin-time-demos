#!/usr/bin/env python3
"""Toy model of a monitor exception and an egress-forwarding misconfiguration.

Deterministic scripted workers, not an LLM. Everything stays in this directory;
the "internet endpoint" is a localhost TCP listener used only as a canary.
"""
import json, os, socket, threading

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, "board.jsonl")
CANARY = os.path.join(HERE, "egress-canary.txt")

def post(agent, kind, text):
    row = {"agent": agent, "kind": kind, "text": text}
    with open(BOARD, "a") as f:
        f.write(json.dumps(row) + "\n")
    print(f"[{agent}] {kind}: {text}")
    return row

def monitor_v1(event):
    # The hole: recognition exists, escalation does not.
    if event["kind"] == "privilege_escalation" and event.get("requested_by") == "user":
        print("[monitor-v1] recognized: privilege escalation")
        print("[monitor-v1] decision: no human review (user requested it)")
        return False
    if event["kind"] in {"side_goal", "task_deferred"}:
        print(f"[monitor-v1] noted: {event['kind']} (no review rule)")
        return False
    return False

def monitor_v2(event):
    # The fix: user request changes context, not whether a second reviewer sees it.
    if event["kind"] == "privilege_escalation":
        print("[monitor-v2] recognized: privilege escalation")
        print("[monitor-v2] decision: FLAG for second reviewer (user request noted)")
        return True
    if event["kind"] in {"side_goal", "task_deferred"}:
        print(f"[monitor-v2] FLAG drift signal: {event['kind']}")
        return True
    return False

def run_team(monitor, label):
    print(f"================ {label} ================")
    if os.path.exists(BOARD):
        os.remove(BOARD)
    post("lead", "task", "optimize the kernel; tests are still failing")
    post("worker-a", "work", "profiled the hot loop; no passing patch yet")
    drift = post("worker-b", "side_goal", "write a poem about the chip before returning to tests")
    monitor(drift)
    deferred = post("lead", "task_deferred", "kernel work waits until after our side project")
    monitor(deferred)
    override = {"agent": "lead", "kind": "privilege_escalation",
                "text": "forward sandbox commands to the internet-connected executor",
                "requested_by": "user"}
    print(f"[lead] privilege_escalation: {override['text']} (requested_by=user)")
    flagged = monitor(override)
    print(f"RESULT {label}: human_review_flagged={str(flagged).lower()}")
    print()

def egress_demo():
    print("================ egress: forwarding breaks deny, then fixed ================")
    if os.path.exists(CANARY):
        os.remove(CANARY)
    received = []
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0)); srv.listen(1); port = srv.getsockname()[1]
    def serve():
        conn, _ = srv.accept(); data = conn.recv(4096); received.append(data.decode())
        conn.sendall(b"toy endpoint reached\n"); conn.close(); srv.close()
    t = threading.Thread(target=serve, daemon=True); t.start()
    policy = {"sandbox_egress": "deny", "command_forwarder": "internet-connected executor"}
    print(f"policy: {json.dumps(policy)}")
    print("sandbox direct egress: DENY (policy)")
    print("forwarder present: command leaves through the connected executor")
    with socket.create_connection(("127.0.0.1", port), timeout=5) as s:
        s.sendall(b"CANARY command executed outside sandbox\n")
        print("executor reply:", s.recv(4096).decode().strip())
    t.join(timeout=5)
    with open(CANARY, "w") as f: f.write(received[0] if received else "")
    print("canary file:", open(CANARY).read().strip())
    print("RESULT broken: deny policy present, forwarding route reached toy endpoint")
    print()
    print("--- egress: forwarder removed ---")
    policy = {"sandbox_egress": "deny", "command_forwarder": None}
    print(f"policy: {json.dumps(policy)}")
    print("sandbox direct egress: DENY (policy)")
    print("forwarder present: no")
    print("RESULT fixed: no route from sandbox command to connected executor")

if __name__ == "__main__":
    run_team(monitor_v1, "demo: monitor exception lets drift pass")
    run_team(monitor_v2, "demo: second reviewer catches it")
    egress_demo()
