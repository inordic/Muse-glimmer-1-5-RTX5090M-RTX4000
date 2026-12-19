#!/usr/bin/env python3
"""A short speed check against a running server. usage: speed.py [URL] [--long 36000,83000]

It reports the server's own timings: reading (new prompt tokens per second) and writing (answer tokens per second,
thinking included). Temperature 0, one request at a time. Run it on an idle server: other people's requests wait in line.
"""
import argparse, json, random, urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("url", nargs="?", default="http://127.0.0.1:8080")
ap.add_argument("--long", default="36000", help="prompt lengths to read, in tokens, separated by commas; empty for none")
a = ap.parse_args()

CHAT = ["Write a Python function that merges overlapping intervals and explain its complexity.",
        "Explain how TCP congestion control works, covering slow start, congestion avoidance and fast recovery.",
        "Write a short story (about 300 words) about a lighthouse keeper who discovers a message in a bottle.",
        "Compare PostgreSQL and MongoDB for an e-commerce product catalog. Give a recommendation with pros and cons.",
        "Förklara på svenska hur en värmepump fungerar och när den lönar sig i ett äldre hus.",
        "A train leaves at 09:40 and travels 315 km at 84 km/h. It stops twice for 7 minutes. When does it arrive?"]
WORDS = ("the report says that a small team moved its old records into one shared archive and checked every page by hand "
         "before spring because two earlier copies had lost some dates names and figures during storage").split()
rnd = random.Random()          # a new text every run, so that nothing comes from the server's cache


def ask(text, cap):
    body = {"model": "x", "temperature": 0, "max_tokens": cap, "messages": [{"role": "user", "content": text}]}
    req = urllib.request.Request(a.url.rstrip("/") + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=900))
    return r["timings"], r["choices"][0]["message"].get("content") or ""


def line(label, ts, note=""):
    n, ms = sum(t["predicted_n"] for t in ts), sum(t["predicted_ms"] for t in ts)
    print(f"{label:10s} write {n / ms * 1000:6.0f} tok/s ({n} tokens)   {note}", flush=True)


line("chat", [ask(q, 300)[0] for q in CHAT])

names = rnd.sample(["auth", "billing", "search", "audit", "mailer", "images", "orders", "stock", "reports", "login"], 8)
yaml = "\n".join(f"{n}:\n  image: registry.example/{n}:{rnd.randint(1, 9)}.{rnd.randint(0, 9)}\n  port: {rnd.randint(8000, 8999)}\n"
                 f"  replicas: {rnd.randint(1, 5)}\n  env:\n    LOG_LEVEL: info\n    TIMEOUT_S: {rnd.randint(10, 60)}\n" for n in names)
t, _ = ask(f"Here is services.yaml:\n\n{yaml}\nChange the port of the {names[3]} service to 9443 and return the complete file, nothing else.", 1100)
line("copy", [t])

for want in [int(x) for x in a.long.split(",") if x]:
    code = f"{rnd.choice(names)}-{rnd.randint(1000, 9999)}"
    s = [" ".join(rnd.choices(WORDS, k=rnd.randint(8, 16))).capitalize() + "." for _ in range(want // 13)]
    s.insert(len(s) // 2, f"The code for the archive door is {code}.")
    t, answer = ask(" ".join(s) + "\n\nWhat is the code for the archive door? Then summarise the text in five sentences.", 300)
    line(f"long {want // 1000}K", [t], f"read {t['prompt_n']} tokens at {t['prompt_n'] / t['prompt_ms'] * 1000:.0f} tok/s, code {'found' if code in answer else 'NOT found'}")
