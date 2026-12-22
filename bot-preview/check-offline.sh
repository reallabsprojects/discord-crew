#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 bot.py selftest
python3 test_runtime.py
python3 test_cli.py
(cd Query && python3 -m unittest -q)
(cd Scout && python3 -m unittest -q)
(cd Patch && PATCH_GUILD_ID=111111111111111111 PATCH_CHANNEL_ID=222222222222222222 python3 -m unittest -q && python3 verify_patch_poll.py)
(cd Patch && env -u PATCH_GUILD_ID -u PATCH_CHANNEL_ID python3 -c 'from patch_delivery import deliver; assert deliver(None, 1, "",enabled=True)=="destination-unconfigured"')
