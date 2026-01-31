# Quick Start Guide - Local PostgreSQL Setup

## Prerequisites

1. **PostgreSQL** installed locally
2. **Redis** (optional but recommended for caching)

## Quick Setup Steps

### 1. Install PostgreSQL (if not already installed)

Download from: https://www.postgresql.org/download/windows/

**During installation:**
- Remember the password you set for `postgres` user
- Default port: `5432`

### 2. Check PostgreSQL Status

```bash
check_postgres.bat
```

Or manually check Services:
- Press `Win + R`, type `services.msc`
- Look for `postgresql-x64-XX` service
- Ensure it's **Running**

### 3. Create Database

**Option A: Use the setup script**
```bash
setup_local_db.bat
```

**Option B: Manual creation**
```bash
# Open SQL Shell (psql) from Start Menu
# Or use Command Prompt:
psql -U postgres

# Then run:
CREATE DATABASE code_review_bot;
\q
```

### 4. Update .env File

If your PostgreSQL password is NOT `postgres`, update line 8 in `.env`:

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/code_review_bot
```

Replace `YOUR_PASSWORD` with your actual PostgreSQL password.

### 5. Run Migrations

```bash
alembic upgrade head
```

### 6. Start the Application

```bash
python run.py
```

## Redis Setup (Optional but Recommended)

Redis is used for caching. You can:

**Option 1: Install Redis for Windows**
- Download from: https://github.com/microsoftarchive/redis/releases
- Or use: https://github.com/tporadowski/redis/releases
- Run `redis-server.exe`

**Option 2: Use Docker for Redis only**
```bash
docker run -d -p 6379:6379 redis:7-alpine
```

**Option 3: Skip Redis (for testing)**
- The app will work but caching will be disabled
- Some features may be slower

## Troubleshooting

### "Connection refused" error
- ✅ Check PostgreSQL service is running
- ✅ Verify password in `.env` file
- ✅ Check port 5432 is not blocked by firewall

### "Database does not exist" error
- ✅ Run: `CREATE DATABASE code_review_bot;`
- ✅ Or use: `setup_local_db.bat`

### "psql: command not found"
- Add PostgreSQL bin to PATH:
  - `C:\Program Files\PostgreSQL\15\bin` (adjust version number)
  - Add to System Environment Variables

## Useful Commands

```bash
# Check PostgreSQL service status
sc query postgresql-x64-15

# Start PostgreSQL service (as Administrator)
net start postgresql-x64-15

# Stop PostgreSQL service (as Administrator)
net stop postgresql-x64-15

# Connect to database
psql -U postgres -d code_review_bot

# List all databases
psql -U postgres -l
```

## Next Steps

Once PostgreSQL is running and the database is created:

1. ✅ Run migrations: `alembic upgrade head`
2. ✅ Start the app: `python run.py`
3. ✅ Access API docs: http://localhost:8000/docs
