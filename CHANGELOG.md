# Changelog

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
