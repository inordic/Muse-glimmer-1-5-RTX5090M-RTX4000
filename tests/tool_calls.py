#!/usr/bin/env python3
"""Do tool calls arrive whole, all of them, and only the ones that were meant? usage: tool_calls.py [URL] [tries]

Every line should be right every time. The last case is the one to watch: a file whose text contains an example of a tool
call. Older Basalt versions (we saw it at 47f8ea32d2) lost the text and ran the example as a real call.
"""
import json, sys, urllib.request

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8080").rstrip("/")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3


def tool(name, text, /, **fields):
    return {"type": "function", "function": {"name": name, "description": text, "parameters": {
        "type": "object", "properties": fields, "required": list(fields)}}}


FACTORIAL = tool("factorial", "Factorial of one number", number={"type": "integer"})
WEATHER = tool("get_weather", "Current weather for a city", city={"type": "string"})
ATTRIBUTE = tool("create_attribute", "Create a list attribute", name={"type": "string"}, config={
    "type": "object", "description": 'Settings, for example {"values": ["Car", "Truck"]}', "properties": {}, "required": []})
THREE = "What are the factorials of 5, 7 and 9? Use the tool for each, and send all three calls together."


SEARCH = tool("search_web", "Search the web", query={"type": "string"})
WRITE = tool("write_file", "Write a text file", path={"type": "string"}, text={"type": "string"})
LIST = tool("list_files", "List the files")
EXAMPLE = '<atem:invoke name="list_files"></atem:invoke>'
SAVE = f"Use write_file once to save a file notes.md. Its text must be exactly these two lines:\nExample of a tool call:\n{EXAMPLE}\nCall no other tool."
NAMED = {"type": "function", "function": {"name": "get_weather"}}


def ask(text, tools, stream=False, choice="auto"):
    """The tool calls of one answer, as (name, arguments)."""
    body = {"model": "x", "max_tokens": 1500, "stream": stream, "messages": [{"role": "user", "content": text}], "tools": tools, "tool_choice": choice}
    req = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    raw = urllib.request.urlopen(req, timeout=180).read().decode()
    if not stream:
        calls = json.loads(raw)["choices"][0]["message"].get("tool_calls") or []
        return [(c["function"]["name"], json.loads(c["function"]["arguments"])) for c in calls]
    got = {}
    for line in raw.splitlines():
        if line.startswith("data: {"):
            for c in json.loads(line[6:]).get("choices", []):
                for t in c["delta"].get("tool_calls") or []:
                    x = got.setdefault(t["index"], ["", ""])
                    x[0] += t["function"].get("name") or ""
                    x[1] += t["function"].get("arguments") or ""
    return [(n, json.loads(v)) for _, (n, v) in sorted(got.items())]


def numbers(calls): return sorted(v.get("number", 0) for _, v in calls) == [5, 7, 9]
def cities(calls): return sorted(v.get("city", "").split(",")[0] for _, v in calls) == ["Oslo", "Rome"]
def oslo(calls): return any(n == "get_weather" and "Oslo" in v.get("city", "") for n, v in calls)
def example(calls): return len(calls) == 1 and calls[0][0] == "write_file" and EXAMPLE in calls[0][1].get("text", "")
def settings(calls): return len(calls) == 1 and calls[0][1]["config"].get("values") == ["Car", "Truck"]


for label, good, *job in [("three calls in one answer", numbers, THREE, [FACTORIAL]), ("the same, streamed", numbers, THREE, [FACTORIAL], True),
                          ("two cities", cities, "What is the weather in Oslo and in Rome right now?", [WEATHER]),
                          ("open settings", settings, "Create the list attribute 'vehicle' with the two values Car and Truck, in that order.", [ATTRIBUTE]),
                          ("a tool is required", bool, "Weather in Oslo?", [WEATHER, SEARCH], False, "required"),
                          ("one named tool", oslo, "Weather in Oslo?", [WEATHER, SEARCH], False, NAMED),
                          ("required, fits no tool", bool, "Hi there", [WEATHER, SEARCH], False, "required"),
                          ("a call as example text", example, SAVE, [WRITE, LIST]), ("the same, streamed", example, SAVE, [WRITE, LIST], True)]:
    got = [ask(*job) for _ in range(N)]
    wrong = next((g for g in got if not good(g)), None)
    print(f"{label:28s} right {sum(map(good, got))}/{N}" + (f"   e.g. {wrong}" if wrong is not None else ""), flush=True)
