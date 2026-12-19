# Deploy on AWS EC2 (deliverable 6)

The whole stack (Angular UI, PHP API, Flask API) runs on one Ubuntu EC2 instance with Docker Compose.
`user-data.sh` does all the server setup automatically on the first boot.

## 1. Launch the instance (AWS Console, about 5 minutes)

Region: pick one close to you, e.g. **Asia Pacific (Mumbai) ap-south-1**, and keep it for everything below.

**EC2 → Instances → Launch instances**, then set:

| Setting | Value |
|---|---|
| Name | `santander-devops` |
| AMI | **Ubuntu Server 24.04 LTS** (64-bit **x86**), marked *Free tier eligible* |
| Instance type | **t3.small** (2 GB RAM, recommended), or **t3.micro** (1 GB, works thanks to swap but builds slowly). Only pick a type labelled *Free tier eligible*. |
| Key pair | **Create new key pair**: name `santander-key`, type RSA, format **.pem** (or .ppk for PuTTY). The file downloads once; keep it safe and never commit it. |
| Network settings → Edit | Create security group `santander-sg` with the inbound rules below |
| Configure storage | **20 GiB gp3** (the Docker images need about 4 GB; 8 GiB is too small) |
| Advanced details → **User data** | Paste the entire contents of [`user-data.sh`](user-data.sh) |

### Security group inbound rules

| Type | Port | Source | Why |
|---|---|---|---|
| SSH | 22 | **My IP** | Admin access for you only |
| Custom TCP | 8080 | Anywhere-IPv4 (0.0.0.0/0) | Angular UI, the public link for reviewers |
| Custom TCP | 8000 | Anywhere-IPv4 (0.0.0.0/0) | PHP REST API (`/health`, `/predict`) |
| Custom TCP | 5001 | My IP *(optional)* | Flask reference API, for your own checks only |

Click **Launch instance**.

## 2. Wait for the setup (10–20 minutes)

The first boot installs Docker and builds three images. Watch progress over SSH (Windows PowerShell):

```powershell
ssh -i $HOME\Downloads\santander-key.pem ubuntu@<PUBLIC_IP>
```
```bash
sudo tail -f /var/log/santander-deploy.log
```

It is finished when the log ends with `=== SANTANDER DEPLOY COMPLETE ===`.

If SSH refuses the key on Windows ("bad permissions"), fix the file permissions once:
```powershell
icacls $HOME\Downloads\santander-key.pem /inheritance:r /grant:r "$($env:USERNAME):(R)"
```

## 3. Check it from your PC

Find **Public IPv4 address** and **Public IPv4 DNS** on the instance page.

| What | URL |
|---|---|
| Web app | `http://<PUBLIC_IP>:8080` |
| PHP API health | `http://<PUBLIC_IP>:8000/health` |
| API through the UI proxy | `http://<PUBLIC_IP>:8080/api/health` |

Run the same API test suite CI uses, against the live server:
```powershell
$env:API_BASE_URL = "http://<PUBLIC_IP>:8080/api"; .\.venv\Scripts\python.exe -m pytest -v backend-php/tests
```

## 4. Update after a new push to `main`

```bash
sudo bash /opt/santander/deploy/ec2/update.sh
```

## 5. Manage it with Ansible (optional)

Add the instance to `ansible/inventory.ini` (a commented example is there) to manage it over SSH with the same tooling.

## Cost control (Free plan)

- Only instance types labelled *Free tier eligible* use your Free-plan credits; nothing is charged while you stay on the Free plan.
- **Stop** the instance when you're not demoing (*Instance state → Stop instance*). The containers restart automatically on the next start, but the **public IP changes** after each stop and start.
- **Terminate** it when the project is graded. Also delete the security group and key pair if you no longer need them.
- Don't allocate an Elastic IP; it bills for every hour it isn't attached to a running instance.
- Set a budget alert: *Billing and Cost Management → Budgets → Create budget → Zero spend budget*.
