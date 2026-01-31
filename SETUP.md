# Setup Guide

## Prerequisites

1. **Python 3.11+** - Install from [python.org](https://www.python.org/downloads/)
2. **PostgreSQL 15+** - Install from [postgresql.org](https://www.postgresql.org/download/)
3. **Redis 7+** - Install from [redis.io](https://redis.io/download)
4. **GitHub App** - Create at [GitHub Settings](https://github.com/settings/apps)
5. **OpenAI API Key** - Get from [OpenAI Platform](https://platform.openai.com/api-keys)

## Step-by-Step Setup

### 1. Clone and Navigate

```bash
cd "Code Review and Documentation Bot"
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Linux/Mac:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Database

**Option A: Using Docker Compose (Recommended)**
```bash
docker-compose up -d postgres redis
```

**Option B: Manual Setup**
- Start PostgreSQL service
- Create database: `CREATE DATABASE code_review_bot;`
- Start Redis service

### 5. Configure Environment

```bash
# Copy example file
cp env.example .env

# Edit .env with your values
# Required:
# - GITHUB_APP_ID
# - GITHUB_APP_PRIVATE_KEY_PATH (path to your .pem file)
# - GITHUB_WEBHOOK_SECRET
# - OPENAI_API_KEY
```

### 6. Set Up GitHub App

1. Go to https://github.com/settings/apps
2. Click "New GitHub App"
3. Configure:
   - **Name**: Code Review Bot
   - **Homepage URL**: Your app URL
   - **Webhook URL**: `https://your-domain.com/webhook/pr` (or use ngrok for local testing)
   - **Webhook secret**: Generate and save (add to .env)
4. **Permissions**:
   - Repository permissions:
     - Pull requests: Read & Write
     - Contents: Read
     - Metadata: Read (automatic)
5. **Where can this GitHub App be installed?**: Only on this account (or Any account)
6. Click "Create GitHub App"
7. **Generate a private key**: Download the .pem file and save it
8. Note your **App ID** (add to .env)

### 7. Install GitHub App on Repository

1. Go to your repository
2. Settings → Integrations → GitHub Apps
3. Find your app and click "Configure"
4. Select repositories and click "Install"

### 8. Run Database Migrations

```bash
alembic upgrade head
```

### 9. Start the Application

**Option A: Using the startup script**
```bash
# Windows
start.bat

# Linux/Mac
chmod +x start.sh
./start.sh
```

**Option B: Manual start**
```bash
python run.py
```

The API will be available at `http://localhost:8000`

### 10. Test the Setup

1. **Health Check:**
   ```bash
   curl http://localhost:8000/health
   ```

2. **API Documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

3. **Test Webhook (Local Development):**
   - Use [ngrok](https://ngrok.com/) to expose local server:
     ```bash
     ngrok http 8000
     ```
   - Update GitHub App webhook URL to ngrok URL + `/webhook/pr`
   - Create a test PR to trigger the webhook

## Local Development with ngrok

For local webhook testing:

1. Install ngrok: https://ngrok.com/download
2. Start the application: `python run.py`
3. In another terminal, start ngrok:
   ```bash
   ngrok http 8000
   ```
4. Copy the HTTPS URL (e.g., `https://abc123.ngrok.io`)
5. Update GitHub App webhook URL: `https://abc123.ngrok.io/webhook/pr`
6. Create a test PR to trigger the bot

## Troubleshooting

### Database Connection Issues

- Verify PostgreSQL is running: `pg_isready` or check service status
- Check DATABASE_URL in .env matches your PostgreSQL setup
- Ensure database `code_review_bot` exists

### Redis Connection Issues

- Verify Redis is running: `redis-cli ping` (should return PONG)
- Check REDIS_URL in .env
- Redis is optional for MVP but recommended for caching

### GitHub Webhook Issues

- Verify webhook secret matches in .env and GitHub App settings
- Check webhook delivery logs in GitHub App settings
- Ensure webhook URL is accessible (use ngrok for local testing)
- Verify GitHub App has correct permissions

### LLM API Issues

- Verify OPENAI_API_KEY is set correctly
- Check API key has sufficient credits
- Monitor rate limits in OpenAI dashboard

### Static Analysis Issues

- Ensure Pylint and Bandit are installed: `pip install pylint bandit`
- Check Python version compatibility (3.11+)
- Verify file paths in PR are valid

## Next Steps

- Review [ARCHITECTURE.md](./ARCHITECTURE.md) for system design
- Check [README.md](./README.md) for usage instructions
- Customize prompts in `app/services/reviewer_agent.py`
- Add custom static analysis rules
- Configure deployment for production

## Production Deployment

For production deployment:

1. Set `APP_ENV=production` in .env
2. Use proper secrets management (not .env file)
3. Set up HTTPS with valid SSL certificate
4. Configure proper database backups
5. Set up monitoring and alerting
6. Review security settings in [ARCHITECTURE.md](./ARCHITECTURE.md)
