# syntax=docker/dockerfile:1
# Remotion レンダリング用イメージ（Node 22 + Chrome Headless Shell + FFmpeg + Python）
FROM node:22-bookworm-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
      curl ffmpeg python3 python3-numpy python3-pil python3-jsonschema ca-certificates \
      libnss3 libdbus-1-3 libatk1.0-0 libatk-bridge2.0-0 libgbm1 libasound2 libxrandr2 libxkbcommon0 \
      libxfixes3 libxcomposite1 libxdamage1 libpango-1.0-0 libcairo2 libcups2 libdrm2 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY package.json package-lock.json ./
# 社内プロキシ等で独自 CA が必要な環境では、ビルド時に secret "extra_ca" として渡せる（任意）
RUN --mount=type=secret,id=extra_ca,required=false \
    if [ -f /run/secrets/extra_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/extra_ca; fi; \
    npm ci --no-audit --no-fund --maxsockets=4 --fetch-retries=4 && npx remotion browser ensure

# ソースはビルド時に焼き込まず、compose でリポジトリをマウントする（node_modules はイメージ側を使う）
ENV REMOTION_CONCURRENCY=4
CMD ["bash", "docker/make-short.sh", "tkg-short"]
