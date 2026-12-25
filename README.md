# Muse Glimmer 1.5 30B on a 24 GB card

A fast setup for Meta's Muse Glimmer 1.5 30B on one **RTX 5090 Laptop GPU** (24 GB, 175 W): 262K context, two requests at the same time, images, tool calls and an OpenAI-compatible API. It runs on [Basalt](https://github.com/jesdga95/basalt), with two small patches of ours.

All numbers were measured on our own machine in December 2026, with the same requests each time.

| Tokens per second, one user | llama.cpp, where we started | 20 December | **This version, 24 December** |
|---|---:|---:|---:|
| Read a 36K-token prompt | 1,653 | 4,427–4,514 | **4,870–4,883** |
| Read an 83K-token prompt | 1,486 | 3,353–3,428 | **3,705–3,750** |
| Write, chat | 76 | 122 | **134** |
| Write, agent turns | 204 | 259–262 | **276–278** |
| Write after a 36K prompt | 69 | 99 | **119** |
| Write after an 83K prompt | 60 | 69–70 | **88** |
| Write, copying text | 512 | 449–450 | **535–541** |

| Two users at once, this version | |
|---|---:|
| First word of a short question while an 80K text is read | 1.7 s (22.6 s with one slot) |
| Two essays at the same time, each | 107 and 82 tok/s |
| Two chats of about 235K tokens at once | both fit on the card and were answered right* |

*Measured on 22 December with the Basalt version of that day and four slots.

- **Reading is almost three times as fast as where we started.** A new 36K-token prompt takes about 7.5 seconds instead of 22.
- **Long chats gained the most this time:** 25% faster writing after 83K than on 20 December.
- **Quality is a tie:** 107 of 124 on our own test, against 108 where we started. One setup moves about 5 points between runs.
- **A fault is fixed:** text that contains an example of a tool call is no longer run as a real call.

All numbers and how we measured: [24 December](results/2026-12-24.md), [20 December](results/2026-12-20.md), [19 December](results/2026-12-19.md). What changed: [CHANGELOG.md](CHANGELOG.md).

## RTX 4000 Pro (24 GB)

**We have not tested it yet.** Other Basalt users have, with Muse Glimmer 1.5 30B in the same 4-bit format (NVFP4), one request at a time and 65K context:

| Tokens per second | RTX PRO 4000 Blackwell, 145 W | SFF Edition, 70 W | RTX 5090 Laptop, 175 W |
|---|---:|---:|---:|
| Read 16K | 4,724 | 2,601 | 5,541 |
| Read 64K | 3,770 | 1,965 | 4,219 |
| Write, explanation | 124 | 67 | 161 |
| Write, essay | 88 | 50 | 115 |
| Write, long list of data | 738 | 244 | 885 |

These are single public results from [Basalt's collection](https://github.com/jesdga95/basalt/tree/ddc9c0442bfebf7024937ade39ed010be5ec9768/docs/community/runs/muse-glimmer-1.5-30b), made with different Basalt versions of 21 to 23 December. The 145 W card ran with its clocks locked. How our own server does on the same questions is [here](results/2026-12-24.md#against-basalts-public-results).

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

The first start took over a minute here, and later ones about 5 seconds. The API is at `http://127.0.0.1:8080/v1` (chat completions, completions, responses, and Anthropic's messages), with the model name `muse-glimmer-1-5`. Basalt's web page, with chat and model controls, is on port 8088.

**Coming from an earlier version of this repo?** Stop the service, move `/opt/muse-glimmer15/app` and `/opt/muse-glimmer15/build` away, and run `scripts/1-build.sh` again. The model file stays as it is. Your settings in `/etc/default/muse-glimmer15` still work.

**There is no login.** Both ports listen on the machine itself only. To share them, set `HOST` and `PAGE_HOST` in `/etc/default/muse-glimmer15` to the machine's address, and do that only on a network you trust: whoever can reach them can use the model, and also unload it.

**Which model.** The scripts fetch [Bzzimmy's uncensored copy](https://huggingface.co/Bzzimmy/Muse-Glimmer-1.5-30B-NVFP4-Uncensored) of Meta's NVFP4 release, since that is what we measured, and [Meta's drafter](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant). [Meta's own release](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4) has the same layout: set `MODEL_REPO` and `MODEL_REV` to use it. Basalt's author also offers a [ready model file](https://huggingface.co/jesdga/Muse-Glimmer-1.5-Basalt) made from it. We have not run either one on Basalt.

## Settings that matter

| Setting | Why |
|---|---|
| `--kv int8 --max-context 262144` | The full 262K context fits: 17,956 MiB of 24,463 in use at start, 21,618 at most in our tests of this version |
| `--max-running 2` | Two requests at the same time, the others wait in line. Set `MAX_RUNNING` to change it. Four ran for 2 hours without a crash on 22 December |
| `--conversation-cache-mib 24576` | Older chats wait in system RAM and continue without being read again |
| `CUDA_MODULE_LOADING=LAZY` | **Keep it.** With two or more slots Basalt picks `EAGER`, and on our machine cuBLAS then failed in about half of the starts ([details](results/2026-12-20.md#why-starts-failed-with-two-slots-and-the-fix)) |
| `--reasoning-effort low` | The model always thinks. Changing the effort inside a chat makes the whole chat be read again |
| `--vision dynamic` | The image part stays in system RAM and uses the card only while it reads a picture |

**Check power and cooling.** Reading speed depends on the power limit. On our machine a stopped `nvidia-powerd` service held the card at 95 W instead of 175 W. `nvidia-smi -q -d POWER` shows the limit in use. Under constant load our card reaches 90 °C.

## Our patches

Both apply to commit [`ddc9c0442b`](https://github.com/jesdga95/basalt/commit/ddc9c0442bfebf7024937ade39ed010be5ec9768) of Basalt's main branch, 24 December 2026. They matter once you share the web page on your network.

- [Request texts stay on the server](patches/request-texts-only-on-the-server.patch). The page can show every prompt and reply in full. With the patch it does so only when opened on the server itself.
- [Settings stay on the server](patches/settings-only-on-the-server.patch). The page has a new editor for the server's settings. With the patch it works only on the server itself.

Our earlier patches for tool calls are gone, because Basalt now handles those cases.

## Check your own setup

```bash
python3 tests/speed.py http://127.0.0.1:8080 --long 36000,83000
python3 tests/two_at_once.py http://127.0.0.1:8080
python3 tests/tool_calls.py http://127.0.0.1:8080
```

What they gave on our live server is [here](results/2026-12-24.md#the-scripts-in-this-repo-on-our-live-server).

If starts fail with a cuBLAS status, [`tests/cublas_loading.cpp`](tests/cublas_loading.cpp) shows whether your machine has the same problem as ours. How to build it is in the file.

## Known limits

- Basalt changes daily. We build one fixed commit and have not tested anything newer.
- Two agent jobs started together took 77.5 seconds, against about 70 on the versions before. That is one run of each, so it may be chance.
- Not tested: this version for more than 15 minutes of steady load, and a restart of the whole machine.
- The numbered scripts are tidied copies of the commands we ran. The patches apply to a clean copy of the source, the checks in the download script pass on our files, and the convert script has run in full. We have not yet run all three in a row on a clean machine.
- Pictures must be sent inside the request (base64). Links to pictures are refused.
- Setting the effort to `none` gives `low`.

## Credits

[Basalt](https://github.com/jesdga95/basalt) and its contributors, Meta for [Muse Glimmer 1.5](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-NVFP4) and its drafter, [Bzzimmy](https://huggingface.co/Bzzimmy) for the model build, and [llama.cpp](https://github.com/ggml-org/llama.cpp). Our setup for Muse Glimmer 1.0 is in [rtx5090m-muse-glimmer-30b](https://github.com/inordic/rtx5090m-muse-glimmer-30b).
