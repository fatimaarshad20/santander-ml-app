#!/bin/bash
# =============================================================================
# EC2 "User data" script: paste the whole file into
#   Launch instance -> Advanced details -> User data
# It runs once, as root, on the instance's first boot (Ubuntu 24.04 LTS) and:
#   1. adds a 4 GB swap file (free-tier instances have only 1 GB RAM),
#   2. installs Docker Engine + the Docker Compose plugin,
#   3. clones the public GitHub repo and starts the full stack.
# Progress log on the server:  sudo tail -f /var/log/santander-deploy.log
# =============================================================================
set -euxo pipefail
exec > >(tee -a /var/log/santander-deploy.log) 2>&1

REPO_URL="https://github.com/fatimaarshad20/santander-ml-app.git"
BRANCH="main"
APP_DIR="/opt/santander"
APP_USER="ubuntu"

echo "=== Santander deploy started: $(date -u) ==="

# ---- 1. Swap: lets the Angular build and Python installs fit in 1 GB RAM ----
if ! grep -q "^/swapfile" /proc/swaps; then
  fallocate -l 4G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q '^/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# ---- 2. Docker Engine + Compose plugin (official Docker apt repository) -----
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y ca-certificates curl git
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
. /etc/os-release
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${UBUNTU_CODENAME:-$VERSION_CODENAME} stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker
usermod -aG docker "$APP_USER"   # lets the ubuntu user run docker without sudo

# ---- 3. Get the code and start the stack ------------------------------------
if [ -d "$APP_DIR/.git" ]; then
  git -C "$APP_DIR" fetch --depth 1 origin "$BRANCH"
  git -C "$APP_DIR" reset --hard "origin/$BRANCH"
else
  git clone --depth 1 --branch "$BRANCH" "$REPO_URL" "$APP_DIR"
fi
cd "$APP_DIR"
[ -f .env ] || cp .env.example .env
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

# Containers use "restart: unless-stopped", so they come back after a reboot
# or after the instance is stopped and started again.
docker compose up -d --build --wait --wait-timeout 1200
docker compose ps

# ---- 4. Self-check -----------------------------------------------------------
curl -fsS http://localhost:8000/health && echo
curl -fsS http://localhost:8080/api/health && echo
curl -fsS -o /dev/null -w "UI HTTP %{http_code}\n" http://localhost:8080/

echo "=== SANTANDER DEPLOY COMPLETE: $(date -u) ==="
