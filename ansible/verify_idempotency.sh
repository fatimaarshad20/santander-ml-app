#!/usr/bin/env bash
# Runs install_monitoring.yml twice and fails unless:
#   - both runs succeed (failed=0, unreachable=0), and
#   - the second run changes nothing (changed=0 on every host) -> idempotent.
# Run inside the santander-ansible image (see ansible/README.md).
set -euo pipefail
cd "$(dirname "$0")"

run() {
  echo "================ Ansible run $1 ================"
  ansible-playbook install_monitoring.yml | tee "/tmp/ansible-run-$1.log"
}

run 1
run 2

recap=$(sed -n '/PLAY RECAP/,$p' /tmp/ansible-run-2.log)
echo
echo "Second-run recap:"
echo "$recap"

if echo "$recap" | grep -Eq 'failed=[1-9]|unreachable=[1-9]'; then
  echo "FAIL: second run had failed or unreachable hosts"; exit 1
fi
if echo "$recap" | grep -Eq 'changed=[1-9]'; then
  echo "FAIL: playbook is NOT idempotent (second run changed something)"; exit 1
fi
echo "PASS: playbook is idempotent (changed=0 on every host on the second run)"
