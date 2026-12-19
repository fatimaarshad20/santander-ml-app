# Ansible automation (deliverable 7)

Ansible configures the **running Docker Compose containers** after they start.
It installs monitoring tools, deploys a status script, and checks every service is healthy.

| File | Purpose |
|---|---|
| `inventory.ini` | The managed hosts: the 3 containers, grouped by OS (Debian backends, Alpine frontend). Ansible connects through the Docker API (`community.docker.docker`), so the containers don't need SSH. |
| `install_monitoring.yml` | The playbook. It installs Python (so Ansible modules can run), then `procps`, `htop`, `curl` and `iproute2`. It deploys `/usr/local/bin/santander-monitor`, verifies each package is installed and runs, and checks each service's health endpoint. |
| `templates/santander-monitor.sh.j2` | The status script template: uptime, memory, top processes, listening ports and health. |
| `verify_idempotency.sh` | Runs the playbook twice. It fails unless the second run reports `changed=0` on every host. |
| `Dockerfile` | The Ansible control node, so Ansible runs the same on Windows and in CI. |
| `ansible.cfg` | Points Ansible at the inventory. |

## Run it (Windows PowerShell, from the repo root)

```powershell
docker compose up -d --wait
docker build -t santander-ansible ansible
docker run --rm -v //var/run/docker.sock:/var/run/docker.sock -v "${PWD}/ansible:/ansible" santander-ansible
```

Prove idempotency (two runs, the second must change nothing):

```powershell
docker run --rm -v //var/run/docker.sock:/var/run/docker.sock -v "${PWD}/ansible:/ansible" santander-ansible bash verify_idempotency.sh
```

Use the deployed monitor inside any container:

```powershell
docker exec santander-php-backend santander-monitor
```

## Expected result

| Run | `changed` per host | Why |
|---|---|---|
| 1st, on fresh containers | 3 | Python bootstrap, packages and monitor script installed |
| 2nd and later | **0** | Everything is already in the desired state, so it's idempotent |

GitHub Actions runs the same check in `.github/workflows/ansible-ci.yml`.

Changes made inside a container are lost when the container is recreated (`docker compose up --force-recreate`).
That is expected for containers: re-run the playbook to restore the desired state.

## Later: AWS EC2

When the EC2 host exists, add it to `inventory.ini` (a commented example is there) to manage the server over SSH with the same tooling.
