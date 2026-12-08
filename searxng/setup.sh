#!/bin/bash
# Installs SearXNG into /opt/searxng (venv with Python 3.12 via uv) inside WSL Ubuntu. Run as root.
set -ex
export DEBIAN_FRONTEND=noninteractive
timeout 600 apt-get update -qq
timeout 900 apt-get install -y -qq git curl ca-certificates build-essential libxslt1-dev zlib1g-dev libffi-dev libssl-dev
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin sh
[ -d /opt/searxng/.git ] || git clone --depth 1 https://github.com/searxng/searxng /opt/searxng
cd /opt/searxng
git log -1 --format='%H %cd'
uv venv --python 3.12 /opt/searxng-venv
. /opt/searxng-venv/bin/activate
uv pip install -U pip setuptools wheel pyyaml msgspec typing_extensions pybind11
uv pip install --no-build-isolation -e .
mkdir -p /etc/searxng
cat > /etc/searxng/settings.yml <<EOF
use_default_settings: true
general:
  instance_name: "local-searxng"
search:
  formats: [html, json]
server:
  bind_address: "127.0.0.1"
  port: 8888
  secret_key: "$(head -c 24 /dev/urandom | base64 | tr -d '/+=')"
  limiter: false
  public_instance: false
engines:
  - name: duckduckgo
    disabled: true
  - name: duckduckgo images
    disabled: true
EOF
echo SETUP OK
