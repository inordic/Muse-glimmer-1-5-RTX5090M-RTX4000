# Shared settings; every script here reads this file. Override any of them in the environment.
ROOT=${ROOT:-/opt/muse-glimmer15}              # everything is installed below this folder
CUDA_HOME=${CUDA_HOME:-/usr/local/cuda-13.2}

BASALT_REPO=https://github.com/jesdga95/basalt
BASALT_COMMIT=ddc9c0442bfebf7024937ade39ed010be5ec9768      # main, 24 December 2026 (0.11.0 plus later fixes), as measured that night

MODEL_REPO=${MODEL_REPO:-Bzzimmy/Muse-Glimmer-1.5-30B-NVFP4-Uncensored}
MODEL_REV=${MODEL_REV:-68330ef0ef16e86511b56b780a9f02885960f5d3}
DRAFTER_REPO=${DRAFTER_REPO:-meta-models/Muse-Glimmer-1.5-30B-NVFP4-assistant}
DRAFTER_REV=${DRAFTER_REV:-29586efd3008f8df8f0c6fd573ec283e3cd85e43}
PACK=${PACK:-$ROOT/muse-glimmer15.basalt}
