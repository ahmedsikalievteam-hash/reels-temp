#!/bin/bash
# Разворачивает монтажную студию Ахмеда в новом чате. Запуск: bash kit/setup.sh (из корня клона reels-temp)
set -e; R=$(pwd)
mkdir -p /home/claude/fonts /home/claude/models /home/claude/tools /home/claude/shims /home/claude/edit
cp kit/fonts/* /home/claude/fonts/; cp kit/models/seg.tflite /tmp/seg.tflite; cp kit/models/seg.tflite /home/claude/models/
cp tools/*.py /home/claude/tools/; rm -rf /home/claude/shims/torchaudio; cp -r tools/torchaudio_shim /home/claude/shims/torchaudio
pip install --break-system-packages -q antlr4-python3-runtime==4.9.3 freetype-py uharfbuzz demucs 2>&1 | tail -1
pip install --break-system-packages -q faster-whisper mediapipe opencv-contrib-python pillow fonttools brotli numpy 2>&1 | tail -1
pip install --break-system-packages -q git+https://github.com/salute-developers/GigaAM.git 2>&1 | tail -1
python3 -c "import torch" 2>/dev/null || pip install --break-system-packages -q torch --index-url https://download.pytorch.org/whl/cpu
# LaMa (чистка фонов) — 3 части в ветке kit-models
if [ ! -s /home/claude/models/big-lama.pt ]; then
  git fetch -q --depth 1 origin kit-models && git archive FETCH_HEAD | tar -x -C /tmp/ && cat /tmp/lama.part* > /home/claude/models/big-lama.pt && rm -f /tmp/lama.part*
fi
ldconfig -p | grep -q libEGL.so.1 || (apt-get -qq update && apt-get -qq install -y libegl1 libgles2 >/dev/null) || true
command -v ffmpeg >/dev/null || (apt-get -qq update && apt-get -qq install -y ffmpeg >/dev/null)
python3 -c "import sys;sys.path.insert(0,'/home/claude/shims');import gigaam;gigaam.load_model('v3_rnnt');gigaam.load_model('v3_e2e_rnnt');print('GigaAM ok')"
ls -la /home/claude/models; echo "СТУДИЯ ГОТОВА"
