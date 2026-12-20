#!/usr/bin/env python3
"""What happens when two callers want the server at the same moment? usage: two_at_once.py [URL] [--read 40000]

Seconds until the first word of a short question: alone, while a long text is being read, and while another answer is written.
Then the writing speed of one answer alone and of two at once. Made-up text, new every run. Run it on an idle server.
"""
import argparse, json, random, threading, time, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("url", nargs="?", default="http://127.0.0.1:8080")
ap.add_argument("--read", type=int, default=40000, help="length of the long text, in tokens (roughly)")
a = ap.parse_args()
rnd = random.Random()
COLOURS, PLACES = ["red", "blue", "green", "white", "black"], ["shelf", "drawer", "crate", "locker"]


def ask(text, cap):
    """Seconds to the first word and to the end, tokens written, and the answer."""
    body = {"model": "x", "stream": True, "stream_options": {"include_usage": True}, "temperature": 0, "max_tokens": cap,
            "messages": [{"role": "user", "content": text}]}
    req = urllib.request.Request(a.url.rstrip("/") + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    t0, first, answer, usage = time.time(), None, "", {}
    with urllib.request.urlopen(req, timeout=900) as r:
        for line in r:
            if not line.startswith(b"data: {"):
                continue
            event = json.loads(line[6:])
            usage = event.get("usage") or usage
            for c in event.get("choices", []):
                d = c["delta"]
                if d.get("content") or d.get("reasoning_content"):
                    first = first or time.time() - t0
                answer += d.get("content") or ""
    end = time.time() - t0
    return first or end, end, usage.get("completion_tokens", 0), answer.strip()


def both(first, second, gap):
    """Start one request, the other `gap` seconds later, and wait for both."""
    out = [None, None]
    def run(i, job): out[i] = ask(*job)
    ts = [threading.Thread(target=run, args=(i, j)) for i, j in enumerate((first, second))]
    ts[0].start(); time.sleep(gap); ts[1].start()
    for t in ts: t.join()
    return out


def question():
    x, y = rnd.randint(11, 49), rnd.randint(11, 49)
    return (f"What is {x} + {y}? Answer with the number only.", 200), str(x + y)


def essay(topic): return f"Write about 400 words of plain prose about {topic} for a general reader. Note {rnd.random()}.", 700


def speed(r): return r[2] / max(r[1] - r[0], .01)


q, right = question(); r = ask(*q)
print(f"short question, alone:                     first word {r[0]:5.1f} s   {'right' if right in r[3] else 'WRONG: ' + r[3][:60]}", flush=True)

rows = a.read // 17
lines = [f"Entry {i}: the {rnd.choice(COLOURS)} box number {rnd.randint(100, 999)} stands in {rnd.choice(PLACES)} {rnd.randint(1, 60)}." for i in range(rows)]
pick = rows // 3
q, right = question()
long, short = both(("\n".join(lines) + f"\n\nWhat is the box number in entry {pick}? Answer with the number only.", 300), q, 1.5)
want = lines[pick].split("number ")[1].split()[0]
print(f"short question, during a long read:        first word {short[0]:5.1f} s   {'right' if right in short[3] else 'WRONG: ' + short[3][:60]}", flush=True)
print(f"the long read itself:                      first word {long[0]:5.1f} s   {'right' if want in long[3] else 'WRONG: ' + long[3][:60]}", flush=True)

q, right = question()
writing, short = both(essay("old bridges"), q, 1.5)
print(f"short question, while another one writes:  first word {short[0]:5.1f} s   {'right' if right in short[3] else 'WRONG: ' + short[3][:60]}", flush=True)

one = ask(*essay("harbours"))
two = both(essay("lighthouses"), essay("river trade"), 0)
print(f"one answer alone: {speed(one):.0f} tok/s   two at once: {speed(two[0]):.0f} and {speed(two[1]):.0f} tok/s")
