# Changelog

## 19 December 2026

First version. Basalt (draft pull request 3307, commit `564d9fccaf`) with two patches replaces llama.cpp as our engine for Muse Glimmer 1.5.

- Reading a 36K-token prompt went from 1,653 to about 4,460 tokens per second, and chat from 76 to 108.
- Copying text got slower, from 512 to about 390, and agent turns went from 204 to about 195.
- Patched: forced tool calls, and who can read full request texts on the web page.
