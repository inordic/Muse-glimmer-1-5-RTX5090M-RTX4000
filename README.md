# Muse Glimmer 1.5 30B on a 24 GB card

A fast setup for Meta's Muse Glimmer 1.5 30B on one **RTX 5090 Laptop GPU** (24 GB, 175 W), with 262K context, images, tool calls and an OpenAI-compatible API. It runs on [Basalt](https://github.com/jesdga95/basalt), built from its draft Muse Glimmer support, with two small patches of ours.

All numbers were measured on our own machine on 19 December 2026, one request at a time.

| | llama.cpp, Q4_K_M (where we started) | Our patched llama.cpp, NVFP4 | **Basalt, NVFP4 (this repo)** |
|---|---:|---:|---:|
| Read a 36K-token prompt | 1,653 tok/s | 2,804 | **4,442–4,482** |
| Read an 83K-token prompt | 1,486 tok/s | 2,414 | **3,285–3,353** |
| Write, chat | 76 tok/s | 91 | **108** |
| Write after a 36K prompt | 69 tok/s | 81 | **93** |
| Write, agent turns | 204 tok/s | **229** | 194–195 |
| Write, copying text | 512 tok/s | **609** | 390–391 |
| Read an invoice picture and answer | 29.8 s | not timed | **2.3 s** |
| Our quality test, 124 points | 108 | 107 | 105 |

- **Reading is the big win:** 2.7 times as fast as where we started. A new 36K-token prompt takes about 8 seconds instead of 22.
- **Quality is a tie.** The same setup moves about 5 points between runs.
- **Basalt is slower at copying text and slightly slower on agent turns.** It checks at most 16 tokens per step for this model; our llama.cpp build goes further when the answer repeats the prompt. Whole agent jobs still finished sooner on Basalt, because it reads faster: 141 seconds against 157.
- The old picture time is for llama.cpp with the image part on the CPU, as we ran it.

More numbers, and how they were measured: [results/2026-12-19.md](results/2026-12-19.md).

## RTX 4000 Pro (24 GB)

**Not tested yet.** It has the same amount of memory, so the same settings should fit. Expect different speeds. We will add numbers when we have run it.

## Set it up

You need Linux (we use Ubuntu 24.04), an NVIDIA driver for CUDA 13 (ours is 595.58.03), CUDA 13.2 with cuBLAS, GCC 13, CMake, Ninja, Git, curl and Python 3.12 with venv. Plan for about 40 GB of free disk during setup and 20 GB after. Our machine has 64 GB of RAM; with less, lower `CHAT_CACHE_MIB` in the settings file.

```bash
git clone https://github.com/inordic/Muse-glimmer-1-5-RTX5090M-RTX4000
cd Muse-glimmer-1-5-RTX5090M-RTX4000
sudo scripts/1-build.sh      # Basalt at a fixed commit, our patches, the Python environment
sudo scripts/2-download.sh   # model and drafter, 19.3 GB, fixed revisions, checked by sha256
sudo scripts/3-convert.sh    # one model file, compared with the download tensor by tensor
```

Everything lands in `/opt/muse-glimmer15`. Other paths, models or revisions: see [`scripts/common.sh`](scripts/common.sh).

Try it by hand, then install it as a service:

```bash
sudo /opt/muse-glimmer15/serve.sh

sudo cp config/muse-glimmer15.env /etc/default/muse-glimmer15
sudo cp config/muse-glimmer15.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now muse-glimmer15
curl http://127.0.0.1:8080/health
```

The first start took 77 seconds here. The API is at `http://127.0.0.1:8080/v1` (chat completions, completions, responses, and Anthropic's messages), with the model name `muse-glimmer-1-5`. Basalt's web page, with chat and model controls, is on port 8088.

**There is no login.** Both ports listen on the machine itself only. To share them, set `HOST` and `PAGE_HOST` in `/etc/default/muse-glimmer15` to the machine's address, and do that only on a network you trust: whoever opens the page can also change the model's settings.

**Which model.** The scripts fetch [Bzzimmy's uncensored copy](https://huggingface.co/Bzzimmy/Muse-Glimmer-1.5-30B-NVFP4-Uncensored) of Meta's NVFP4 release, since that is what we measured, and [Meta's drafter](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant). [Meta's own release](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4) has the same layout: set `MODEL_REPO` and `MODEL_REV` to use it. Basalt's author also offers a [ready model file](https://huggingface.co/jesdga/Muse-Glimmer-1.5-Basalt) made from it. We have not run either one on Basalt.

## Settings that matter

| Setting | Why |
|---|---|
| `--kv int8 --max-context 262144` | The full 262K context fits: 17,980 MiB of 24,463 in use at start, 19,870 after a 249K-token chat |
| `--conversation-cache-mib 12288` | Older chats wait in system RAM. Three chats of 36K, 60K and 90K tokens taking turns came back in 0.4 to 1.1 seconds |
| `--max-running 1` | One request at a time gets full speed; the others wait in line |
| `--reasoning-effort low` | The model always thinks. Changing the effort inside a chat makes the whole chat be read again |
| `--vision dynamic` | The image part stays in system RAM and uses the card only while it reads a picture |

**Check the power limit.** Reading speed depends on it. On our machine a stopped `nvidia-powerd` service held the card at 95 W instead of 175 W. `nvidia-smi -q -d POWER` shows the limit in use.

## Our patches

Both apply to commit `564d9fccaf` of [Basalt's draft pull request 3307](https://github.com/jesdga95/basalt/pull/3307).

1. [Forced tool calls](patches/0001-glimmer-forced-tool-calls.patch). With `tool_choice` set to `required` or to a named tool, the call came back as plain text. When one tool was named, 0 of 8 calls were right before the patch and 8 of 8 after it.
2. [Request texts stay on the server](patches/0002-request-texts-only-on-the-server.patch). The web page can show every prompt and reply in full. With the patch it does so only when opened on the server itself.

## Check your own setup

```bash
python3 tests/speed.py http://127.0.0.1:8080 --long 36000,83000
python3 tests/forced_tools.py http://127.0.0.1:8080
```

On our live server `speed.py` gave 107 tok/s for chat, 381 for copying and 4,632 for reading 36K tokens.

## Known limits

- The engine code is a **draft**, hours old when we built it. Newer commits exist and their author reports faster writing. We have not tested them.
- Not tested: many hours of steady running, and a restart of the whole machine.
- The numbered scripts are tidied copies of the commands we ran. We have not yet run them from start to finish on a clean machine.
- Forcing a tool on a message that fits no tool still gives text about half the time.
- Pictures must be sent inside the request (base64). Links to pictures are refused.
- Setting the effort to `none` gives `low`.

## Credits

[Basalt](https://github.com/jesdga95/basalt) and its contributors, Meta for [Muse Glimmer 1.5](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4) and its drafter, [Bzzimmy](https://huggingface.co/Bzzimmy) for the model build, and [llama.cpp](https://github.com/ggml-org/llama.cpp). Our setup for Muse Glimmer 1.0 is in [rtx5090m-muse-glimmer-30b](https://github.com/inordic/rtx5090m-muse-glimmer-30b).
