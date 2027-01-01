#!/bin/bash
# Doppio clic su macOS (o eseguito da Claude Code). Non è mai stato eseguito su un Mac.
cd "$(dirname "$0")/.." || exit 1
LOG="$HOME/Desktop/allvideo-test-mac.log"
[ -d "$HOME/Desktop" ] || LOG="$PWD/allvideo-test-mac.log"
{
  sw_vers; python3 --version; node --version; ffmpeg -version | head -1
  python3 scripts/allvideo.py doctor
  python3 scripts/allvideo.py prepara voce cas stili pixel manim cinema onetake
  ALLVIDEO_PROVE="$HOME/allvideo-prove" python3 scripts/allvideo.py test
  command -v claude && claude --version
} 2>&1 | tee "$LOG"
echo "Rapporto: $LOG"
