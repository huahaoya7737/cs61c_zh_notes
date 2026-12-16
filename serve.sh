#!/usr/bin/env bash
# 启动本地预览服务器
set -e
cd "$(dirname "$0")"
PORT="${1:-8000}"
echo "→ http://127.0.0.1:${PORT}"
exec python3 -m http.server "$PORT" --directory build
