#!/usr/bin/env python3
"""Does a forced tool call come back as a tool call? usage: forced_tools.py [URL] [tries]

Without patch 0001, "named tool" and "required, one tool" gave 0 proper calls of 8. With it: 8 of 8.
"required, not fitting" forces a tool on a message that fits none; about half of those still come back as text.
"""
import json, sys, urllib.error, urllib.request

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080").rstrip("/")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 8


def tool(name, text, arg):
    return {"type": "function", "function": {"name": name, "description": text, "parameters": {
        "type": "object", "properties": {arg: {"type": "string"}}, "required": [arg]}}}


TOOLS = [tool("get_weather", "Current weather for a city", "city"), tool("search_web", "Search the web", "query")]
NAMED = {"type": "function", "function": {"name": "get_weather"}}
CASES = [("auto", "Weather in Oslo?", "auto", TOOLS), ("required", "Weather in Oslo?", "required", TOOLS),
         ("required, one tool", "Weather in Oslo?", "required", TOOLS[:1]), ("named tool", "Weather in Oslo?", NAMED, TOOLS),
         ("required, not fitting", "Hi there", "required", TOOLS)]


def ask(text, choice, tools):
    body = {"model": "x", "max_tokens": 800, "messages": [{"role": "user", "content": text}], "tools": tools, "tool_choice": choice}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    try:
        m = json.load(urllib.request.urlopen(req, timeout=120))["choices"][0]["message"]
    except urllib.error.HTTPError as e:
        return False, e.read().decode(errors="replace")[:120]
    calls = m.get("tool_calls")
    return bool(calls), calls[0]["function"] if calls else (m.get("content") or "")[:80]


for label, text, choice, tools in CASES:
    got = [ask(text, choice, tools) for _ in range(N)]
    sample = next((x for ok, x in got if not ok), got[0][1])
    print(f"{label:22s} proper calls {sum(ok for ok, _ in got)}/{N}   e.g. {sample}", flush=True)
