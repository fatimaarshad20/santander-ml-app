#!/bin/bash
# Redeploy the latest main branch on the EC2 instance.
# Usage (on the server):  sudo bash /opt/santander/deploy/ec2/update.sh
set -euo pipefail
cd /opt/santander
git fetch --depth 1 origin main
git reset --hard origin/main
docker compose up -d --build --wait --wait-timeout 1200
docker image prune -f
docker compose ps
curl -fsS http://localhost:8080/api/health && echo
