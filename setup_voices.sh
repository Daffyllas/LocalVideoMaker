#!/usr/bin/env bash
# Downloads the free Piper neural voices (human-sounding TTS) into ./voices
set -e
mkdir -p voices && cd voices
BASE="https://github.com/rhasspy/piper/releases/download/v0.0.2"
for v in voice-en-us-ryan-high voice-en-us-libritts-high; do
  echo "downloading $v ..."
  curl -L -o "$v.tar.gz" "$BASE/$v.tar.gz"
  tar xzf "$v.tar.gz" && rm -f "$v.tar.gz"
done
echo "voices ready:"; ls *.onnx
