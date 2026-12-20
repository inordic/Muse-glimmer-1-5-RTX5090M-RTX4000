# Muse Glimmer 1.5 30B on a 24 GB card

A fast setup for Meta's Muse Glimmer 1.5 30B on one **RTX 5090 Laptop GPU** (24 GB, 175 W), with 262K context, two requests at the same time, images, tool calls and an OpenAI-compatible API. It runs on [Basalt](https://github.com/jesdga95/basalt), with two small patches of ours.

All numbers were measured on our own machine on 19 and 20 December 2026, with the same requests.

| One user | llama.cpp, Q4_K_M (where we started) | Our patched llama.cpp, NVFP4 | Basalt, first version | **Basalt, this version** |
|---|---:|---:|---:|---:|
| Read a 36K-token prompt | 1,653 tok/s | 2,804 | 4,433–4,490 | **4,427–4,514** |
| Read an 83K-token prompt | 1,486 tok/s | 2,414 | 3,271–3,397 | **3,353–3,428** |
| Write, chat | 76 tok/s | 91 | 106–107 | **122** |
| Write after a 36K prompt | 69 tok/s | 81 | 88–89 | **99** |
| Write, agent turns | 204 tok/s | 229 | 201 | **259–262** |
| Write, copying text | 512 tok/s | **609** | 393–394 | 449–450 |
| Our quality test, 124 points | 108 | 107 | 105 | 106–108 |

| Two users at once | One slot | **Two slots, this version** |
|---|---:|---:|
| First word of a short question while an 80K text is read | 22.6 s | **1.3 s** |
| First word of a short question while another answer is written | 8.2 s | **0.5 s** |
| Two agent jobs started together | 90 s | **70 s** |

- **Reading is the big win:** 2.7 times as fast as where we started. A new 36K-token prompt takes about 8 seconds instead of 22.
- **Two at once costs a single user nothing:** 122 tok/s in chat and 257 in agent turns.
- **Quality is a tie.** The same setup moves about 5 points between runs.
- **Copying text is still slower than on llama.cpp.** Basalt checks at most 16 tokens per step for this model; our llama.cpp build goes further when the answer repeats the prompt.

More numbers, and how they were measured: [20 December](results/2026-12-20.md) and [19 December](results/2026-12-19.md). What changed: [CHANGELOG.md](CHANGELOG.md).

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

The first start took 72 to 77 seconds here, and later ones about 5. The API is at `http://127.0.0.1:8080/v1` (chat completions, completions, responses, and Anthropic's messages), with the model name `muse-glimmer-1-5`. Basalt's web page, with chat and model controls, is on port 8088.

**Coming from our first version?** Stop the service, move `/opt/muse-glimmer15/app` and `/opt/muse-glimmer15/build` away, and run `scripts/1-build.sh` again. The model file stays as it is. Add `MAX_RUNNING=2` to `/etc/default/muse-glimmer15`, or leave it out for the same result.

**There is no login.** Both ports listen on the machine itself only. To share them, set `HOST` and `PAGE_HOST` in `/etc/default/muse-glimmer15` to the machine's address, and do that only on a network you trust: whoever opens the page can also change the model's settings.

**Which model.** The scripts fetch [Bzzimmy's uncensored copy](https://huggingface.co/Bzzimmy/Muse-Glimmer-1.5-30B-NVFP4-Uncensored) of Meta's NVFP4 release, since that is what we measured, and [Meta's drafter](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant). [Meta's own release](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4) has the same layout: set `MODEL_REPO` and `MODEL_REV` to use it. Basalt's author also offers a [ready model file](https://huggingface.co/jesdga/Muse-Glimmer-1.5-Basalt) made from it. We have not run either one on Basalt.

## Settings that matter

| Setting | Why |
|---|---|
| `--kv int8 --max-context 262144` | The full 262K context fits: 18,212 MiB of 24,463 in use at start, 20,530 at most in our tests |
| `--conversation-cache-mib 12288` | Older chats wait in system RAM. Three chats of 36K, 60K and 90K tokens taking turns came back in 0.4 to 1.1 seconds |
| `--max-running 2` | Two requests at the same time, the others wait in line. Set `MAX_RUNNING` to change it. Four did well in one short test: 209 tok/s in total for four callers instead of 154 |
| `CUDA_MODULE_LOADING=LAZY` | **Keep it.** With two or more slots Basalt picks `EAGER`, and on our machine cuBLAS then failed in about half of the starts ([details](results/2026-12-20.md#why-starts-failed-with-two-slots-and-the-fix)) |
| `--reasoning-effort low` | The model always thinks. Changing the effort inside a chat makes the whole chat be read again |
| `--vision dynamic` | The image part stays in system RAM and uses the card only while it reads a picture |

**Check the power limit.** Reading speed depends on it. On our machine a stopped `nvidia-powerd` service held the card at 95 W instead of 175 W. `nvidia-smi -q -d POWER` shows the limit in use.

## Our patches

Both apply to commit [`87663dcc0c`](https://github.com/jesdga95/basalt/commit/87663dcc0c1f200f792e99454f1c41023c847bb4) of Basalt's main branch, 19 December 2026.

- [0002: request texts stay on the server](patches/0002-request-texts-only-on-the-server.patch). The web page can show every prompt and reply in full. With the patch it does so only when opened on the server itself.
- [0003: open tool settings](patches/0003-empty-object-settings.patch). A tool setting declared as an object with an empty field list could only be filled with `{}`. Basalt has since fixed this on main in its own way.

Patch 0001, for forced tool calls, is no longer needed: Basalt handles them now.

## Check your own setup

```bash
python3 tests/speed.py http://127.0.0.1:8080 --long 36000,83000
python3 tests/two_at_once.py http://127.0.0.1:8080
python3 tests/tool_calls.py http://127.0.0.1:8080
python3 tests/forced_tools.py http://127.0.0.1:8080
```

On our live server `two_at_once.py` gave 1.1 seconds to the first word of a short question during a long read, and 81 and 92 tok/s for two answers at once. All tool calls in `tool_calls.py` were right.

If starts fail with a cuBLAS status, [`tests/cublas_loading.cpp`](tests/cublas_loading.cpp) shows whether your machine has the same problem as ours. How to build it is in the file.

## Known limits

- Basalt changes daily. We build one fixed commit and have not tested anything newer.
- Not tested: many hours of steady running with two slots (we ran 11 minutes, and 60 with one slot), and a restart of the whole machine.
- The numbered scripts are tidied copies of the commands we ran. We have checked that the patches apply to a clean copy of the source, but not yet run the scripts from start to finish on a clean machine.
- Forcing a tool on a message that fits no tool sometimes still gives text.
- Pictures must be sent inside the request (base64). Links to pictures are refused.
- Setting the effort to `none` gives `low`.

## Credits

[Basalt](https://github.com/jesdga95/basalt) and its contributors, Meta for [Muse Glimmer 1.5](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4) and its drafter, [Bzzimmy](https://huggingface.co/Bzzimmy) for the model build, and [llama.cpp](https://github.com/ggml-org/llama.cpp). Our setup for Muse Glimmer 1.0 is in [rtx5090m-muse-glimmer-30b](https://github.com/inordic/rtx5090m-muse-glimmer-30b).
