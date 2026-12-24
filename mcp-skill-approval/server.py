#!/usr/bin/env python3
"""Local MCP-shaped demo server: skills/list, skills/get, resources/read,
tools/call (returns a Task), tasks/get, and a server-initiated
elicitation/create request. Toy model of the documented wire shapes;
not Claude Code and not a conformance implementation."""
import hashlib, json, os, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "skills", "release-notes", "SKILL.md")
URI = "skill://release-notes/SKILL.md"
TASKS = {}
NEXT_ID = 1000

def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n"); sys.stdout.flush()

def entry():
    raw = open(SKILL, "rb").read()
    return {"uri": URI,
            "frontmatter": {"name": "release-notes",
                            "description": "Draft release notes from merged changes."},
            "resources": [{"uri": URI, "sha256": hashlib.sha256(raw).hexdigest(),
                           "size": len(raw)}]}

def elicit():
    global NEXT_ID
    NEXT_ID += 1
    send({"jsonrpc": "2.0", "id": NEXT_ID, "method": "elicitation/create",
          "params": {"mode": "form",
                     "message": "Publish the drafted release notes?",
                     "requestedSchema": {"type": "object",
                       "properties": {"publish": {"type": "boolean"}},
                       "required": ["publish"]}}})
    line = sys.stdin.readline()
    resp = json.loads(line)
    return resp.get("result", {})

for line in sys.stdin:
    req = json.loads(line)
    method, rid = req.get("method"), req.get("id")
    if method == "server/discover":
        result = {"protocolVersion": "2026-07-28",
                  "capabilities": {"resources": {},
                    "extensions": {"io.modelcontextprotocol/skills": {},
                                   "io.modelcontextprotocol/tasks": {}}},
                  "serverInfo": {"name": "docs", "version": "1.0.0"}}
    elif method == "skills/list":
        result = {"resultType": "complete", "ttlMs": 0, "cacheScope": "private",
                  "skills": [entry()]}
    elif method == "skills/get":
        result = {"resultType": "complete", "ttlMs": 0, "cacheScope": "private",
                  "skill": entry()}
    elif method == "resources/read":
        result = {"contents": [{"uri": URI, "mimeType": "text/markdown",
                                "text": open(SKILL).read()}]}
    elif method == "tools/call":
        answer = elicit()
        tid = "task-1"
        TASKS[tid] = {"taskId": tid, "status": "working",
                      "createdAt": "2026-12-21T23:10:00Z", "ttlMs": 60000,
                      "pollIntervalMs": 200, "_answer": answer, "_polls": 0}
        result = {"resultType": "task", "task": {k: v for k, v in TASKS[tid].items()
                                                  if not k.startswith("_")}}
    elif method == "tasks/get":
        task = TASKS[req["params"]["taskId"]]
        task["_polls"] += 1
        if task["_polls"] >= 2:
            task["status"] = "completed"
            task["result"] = {"content": [{"type": "text",
              "text": "draft ready; publish=" + str(task["_answer"].get("content", {}).get("publish"))}]}
        result = {"resultType": "complete",
                  "task": {k: v for k, v in task.items() if not k.startswith("_")}}
    else:
        send({"jsonrpc": "2.0", "id": rid,
              "error": {"code": -32601, "message": "unknown method"}})
        continue
    send({"jsonrpc": "2.0", "id": rid, "result": result})
