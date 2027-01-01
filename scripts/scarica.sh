#!/usr/bin/env bash
# Scarica le fonti (versioni fissate) in ~/allvideo-fonti. Non esegue il loro codice.
set -u; D="${1:-$HOME/allvideo-fonti}"; mkdir -p "$D"; export GIT_LFS_SKIP_SMUDGE=1; ko=0
get(){ n=$(basename "$(dirname "$1")")_$(basename "$1"); [ -e "$D/$n/.ok" ] && return; git init -q "$D/$n" && git -C "$D/$n" fetch -q --depth 1 "https://github.com/$1" "$2" && git -C "$D/$n" checkout -q FETCH_HEAD && touch "$D/$n/.ok" && echo "OK $1" || { echo "ERRORE $1"; ko=1; }; }
get 0xsline/OpenChatCut b0fcb1c237e8711049301b47ebd04b36592f41b2
get Alisa0808/vox-director 6a85a7c341610442a6a5b1885e6e0217ab82a11f
get Moessif/code-video-showcase decd75d0aaaf19f81a50b52d0d02e605178916e0
get Moh4696/cinematic-skill bf435561c6203f90f971300efe952b68b5ec3417
get OpenMontageInc/OpenMontage cdf36a075870201b164c1d865c00dbf7243c9ac0
get Tejashmakwana/motionmaxxing 8c8ec0f2a6f6c9a0da15cd24f7b1298ab298368c
get Vincentwei1021/video-shotcraft 7c8f06b6720833a48809f2201d8085b78fa4a486
get adithya-s-k/manim_skill cef045011722d285692e3381d12d4d637da56e18
get ahujasid/blender-mcp b4b723bbe1f26c3c24ac14802c31eabddc50b0d9
get alexgreensh/anidoodle 4c782c89199ed27ab6394b9b1a744eb61e9fc159
get artemnovitckii/claude-animation-skills e225238a715e5533c0c8f1579eb159a2b849760a
get deenukhan/animation-styles 7f7afbd4c5a216135e51be354cb245dcfabedb3a
get diffusionstudio/lottie 3c72912fad543897f90045ed4d355813837927fc
get digitalsamba/agent-video-toolkit 46db6532d16c587ac46ebb771b7c3734d664e012
get echris6/motion-video-kit e4b1c0004080fe6a0deb883631bad5eba1e5f339
get edenfunf/reelmimic 12ad8dc522756adcb2a5102f368cda27c0aac0f8
get feitangyuan/onetake 10ca725efa17697e31fd48394df0921b18509d97
get heygen-com/hyperframes b091a57706427a78f4cd726f586db7e374536c82
get hypit-ai/hypit 11ddf34c5a5f20cc17e82e9277fc879d2c371fd3
get iart-ai/motion-skills eaa73411fc299ef205c89ada88f0d74f018378d1
get lemomo-ai/lemo-opuscar 439b98af08b04400f8fd8a8dd19cd773c0c96532
get nexu-io/openmotion 7390abc9237e80bf1846d5975f00a532c5c5466c
get nolangz/pixel2motion ac0077c429d44b415ad16fe8ab463f892d00d413
get patch-gg/pixelfx 5294518ce7c72e48b6100a744596e0acf57f2826
get pireel/pireel f5a06e00da77573c52b324864a3742f5ca706aa5
get remotion-dev/skills 82b4a2d87e24bab5384976b91a8aa2ed3da4162a
get vibe-motion/skills f558ec411484b7b20893dff0a1d4408dd386044c
get vincentsch/explainroo 5dbd3af80c278d3646afd0da0a4e524032cf52d8
exit $ko
