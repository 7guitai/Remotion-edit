#!/usr/bin/env bash
set -euo pipefail

# Persist PATH and headless keyring backend for non-interactive shells
sed -i '/case \$- in/,/esac/d' "$HOME/.bashrc" 2>/dev/null || true
grep -qxF 'export PATH="$HOME/.local/bin:$PATH"' "$HOME/.bashrc" || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
grep -qxF 'export PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring' "$HOME/.bashrc" || echo 'export PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring' >> "$HOME/.bashrc"
export PATH="$HOME/.local/bin:$PATH"
export PYTHON_KEYRING_BACKEND=keyrings.alt.file.PlaintextKeyring

# System packages (ffmpeg, Noto CJK Black font, Blender/soundfile runtime libs)
REQUIRED_PKGS=(
  ffmpeg
  fonts-noto-cjk-extra
  libsndfile1
  libxi6
  libxkbcommon0
  libsm6
  libxrender1
  libgl1
  libegl1
  libxfixes3
  libxxf86vm1
)
MISSING_PKGS=()
for pkg in "${REQUIRED_PKGS[@]}"; do
  if ! dpkg -s "$pkg" >/dev/null 2>&1; then
    MISSING_PKGS+=("$pkg")
  fi
done
if [ "${#MISSING_PKGS[@]}" -gt 0 ]; then
  sudo DEBIAN_FRONTEND=noninteractive apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${MISSING_PKGS[@]}"
fi

# Blender 4.5.4 LTS (headless scene build & bundling)
BLENDER_VER="4.5.4"
BLENDER_DIR="$HOME/.local/opt/blender-${BLENDER_VER}-linux-x64"
mkdir -p "$HOME/.local/opt" "$HOME/.local/bin"
if [ ! -x "$BLENDER_DIR/blender" ]; then
  curl -fsSL "https://download.blender.org/release/Blender4.5/blender-${BLENDER_VER}-linux-x64.tar.xz" | tar -xJ -C "$HOME/.local/opt"
fi
ln -sfn "$BLENDER_DIR/blender" "$HOME/.local/bin/blender"

# Google Colab CLI with plaintext keyring backend for headless Linux
if ! command -v colab >/dev/null 2>&1; then
  uv tool install --with keyrings.alt google-colab-cli
fi

# Python packages for cg-lab simulation, audio synthesis, thumbnails, and upload
python3 -c "import numpy, scipy, soundfile, PIL, mujoco, requests" 2>/dev/null || \
  pip install --quiet numpy scipy soundfile pillow mujoco requests
