# Changelog

## 25 December 2026

Basalt main at `ddc9c0442b` (24 December) replaces `87663dcc0c`. Measurements: [22 to 25 December](results/2026-12-24.md).

- Writing is faster: chat from 122 to 134 tokens per second, agent turns from 261 to 277, after 83K from 70 to 88, copying from 449 to 538. Reading 36K went from about 4,480 to 4,880.
- Text that contains an example of a tool call is no longer run as a real call. This fault was in Basalt until after 21 December.
- New patch: the web page's new settings editor works only on the server itself.
- Removed: the patch for open tool settings, which Basalt has fixed. The patches no longer have numbers in their names.
- `2-download.sh` skips one extra file in the model's repository. It is not part of the weights, and the newer converter stops when it finds it.
- Older chats get 24 GiB of system RAM instead of 12. Lower `CHAT_CACHE_MIB` if your machine has less than 64 GB.
- `forced_tools.py` is now part of `tool_calls.py`, which also checks the example-call fault.

## 20 December 2026

Basalt main at `87663dcc0c` replaces the draft version, and two requests now run at the same time.

- Writing is faster: chat from 107 to 122 tokens per second, agent turns from 201 to 261, copying from 394 to 450. Reading is the same.
- A short question no longer waits for a long one: 1.3 seconds to the first word during an 80K read, instead of 22.6.
- `serve.sh` sets `CUDA_MODULE_LOADING=LAZY`. Without it, about half of the starts with two slots failed on our machine.
- Several tool calls in one answer all arrive. Before, only the first one did.
- The patch for forced tool calls is gone, because Basalt now handles them. A new patch lets open tool settings be filled in.
- New tests: two callers at once, tool calls, and a small program that shows the cuBLAS problem without Basalt.
- New setting: `MAX_RUNNING`, the number of requests answered at the same time.

## 19 December 2026

First version. Basalt (draft pull request 3307, commit `564d9fccaf`) with two patches replaces llama.cpp as our engine for Muse Glimmer 1.5.

- Reading a 36K-token prompt went from 1,653 to about 4,460 tokens per second, and chat from 76 to 108.
- Copying text got slower, from 512 to about 390, and agent turns went from 204 to about 195.
- Patched: forced tool calls, and who can read full request texts on the web page.
