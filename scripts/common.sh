# Shared settings; every script here reads this file. Override any of them in the environment.
ROOT=${ROOT:-/opt/muse-glimmer15}              # everything is installed below this folder
CUDA_HOME=${CUDA_HOME:-/usr/local/cuda-13.2}

BASALT_REPO=https://github.com/jesdga95/basalt
BASALT_COMMIT=564d9fccaf18b559eab2a0870a04bf9ff126eac5      # draft PR 3307, as measured on 19 December 2026

MODEL_REPO=${MODEL_REPO:-Bzzimmy/Muse-Glimmer-1.5-30B-NVFP4-Uncensored}
MODEL_REV=${MODEL_REV:-68330ef0ef16e86511b56b780a9f02885960f5d3}
DRAFTER_REPO=${DRAFTER_REPO:-meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant}
DRAFTER_REV=${DRAFTER_REV:-29586efd3008f8df8f0c6fd573ec283e3cd85e43}
PACK=${PACK:-$ROOT/muse-glimmer15.basalt}
