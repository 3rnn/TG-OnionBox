# TG-OnionBox Readme


# TG-OnionBox

Anonymous Telegram relay bot running through the Tor network, fully containerized with Docker.

---

## 🚀 Features

- Telegram message relay (user ↔ admin)
- Tor SOCKS5 tunneling (no direct IP exposure)
- Fully containerized (Docker + Alpine Linux)
- No inbound ports exposed (zero trust design)
- Asyncio-based architecture
- Stateless message routing
- Optional Docker Hub deployment support

---

## 🧱 Architecture

```
User
  ↓
Telegram Cloud
  ↓
Tor Network (SOCKS5)
  ↓
Docker Container (Alpine Linux)
  ↓
Admin Bot Interface
```

---

## 📦 Project Structure

```
TG-OnionBox/
├── app/
│   ├── bot.py
│   └── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Quick Start (Local Deploy)

```bash
git clone https://github.com/3rnn/TG-OnionBox.git
cd TG-OnionBox

cp .env.example .env
nano .env
```

Fill in:

```bash
BOT_TOKEN=your_bot_token
ADMIN_ID=your_telegram_id
```

Run:

```bash
docker compose up -d --build
docker compose logs -f
```

---

## 🧪 Clean Environment Test (Debian 13)

```bash
apt update -y
apt install -y curl wget git

curl -fsSL https://get.docker.com | bash
systemctl enable docker
systemctl start docker

cd /tmp
git clone https://github.com/3rnn/TG-OnionBox.git test
cd test

cp .env.example .env

docker compose up -d --build
docker compose logs -f
```

---

## 🔐 Security Design

- No exposed ports (fully outbound-only)
- Tor network routing enforced
- Secrets stored via environment variables
- No hardcoded tokens or credentials
- Container isolation via Alpine Linux

---

## 📡 Environment Variables

| Variable   | Description         |
|-----------|---------------------|
| BOT_TOKEN | Telegram bot token  |
| ADMIN_ID  | Telegram user ID    |

---

## 🐳 Docker Deploy (One Line)

```bash
docker run -d \
  --name tg-onionbox-instance \
  -e BOT_TOKEN="your_bot_token" \
  -e ADMIN_ID="your_telegram_id" \
  --restart unless-stopped \
  3rnn/tg-onionbox:latest
```

---

## 🛠️ Troubleshooting

- Tor Bootstrap Stuck: If Tor hangs at 5% or 10%, ensure your VPS allows outbound traffic on ports 80, 443, and 9001-9050.
- 401 Unauthorized: Double-check your BOT_TOKEN in the .env file.
- Message Crossing: TG-OnionBox is stateless and uses async task isolation. Each message is processed in its own coroutine, making data crossing architecturally impossible.

---

## ⚠️ Notes

- This project does NOT store messages permanently
- Tor connection is required at runtime
- Designed for secure relay / anonymous routing scenarios

---

## 📜 License

MIT License

