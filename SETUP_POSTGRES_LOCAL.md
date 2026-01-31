# Setting Up PostgreSQL Locally (Windows)

## Step 1: Install PostgreSQL

1. **Download PostgreSQL:**
   - Visit: https://www.postgresql.org/download/windows/
   - Download the installer from EnterpriseDB
   - Or use: https://www.enterprisedb.com/downloads/postgres-postgresql-downloads

2. **Run the Installer:**
   - Run the downloaded `.exe` file
   - Follow the installation wizard
   - **Important:** Remember the password you set for the `postgres` superuser
   - Default port: `5432` (keep this)
   - Default locale: `[Default locale]`

3. **Complete Installation:**
   - The installer will also install pgAdmin (PostgreSQL administration tool)
   - Finish the installation

## Step 2: Verify Installation

1. **Check if PostgreSQL is running:**
   - Open Services (Win + R, type `services.msc`)
   - Look for "postgresql-x64-XX" service
   - Ensure it's running (Status should be "Running")

2. **Or use Command Prompt:**
   ```cmd
   psql --version
   ```

## Step 3: Create the Database

**Option A: Using pgAdmin (GUI)**
1. Open pgAdmin 4 (installed with PostgreSQL)
2. Connect to PostgreSQL server (use the password you set during installation)
3. Right-click on "Databases" → "Create" → "Database"
4. Name: `code_review_bot`
5. Click "Save"

**Option B: Using Command Line (psql)**
```cmd
# Open Command Prompt and run:
psql -U postgres

# Enter your password when prompted
# Then run:
CREATE DATABASE code_review_bot;

# Exit psql:
\q
```

**Option C: Using SQL Shell (psql)**
1. Open "SQL Shell (psql)" from Start Menu
2. Press Enter for all defaults (Server, Database, Port, Username)
3. Enter your password
4. Run: `CREATE DATABASE code_review_bot;`
5. Exit: `\q`

## Step 4: Update .env File

Your `.env` file should already have the correct configuration:
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/code_review_bot
```

**If your PostgreSQL password is different**, update it:
```
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_PASSWORD@localhost:5432/code_review_bot
```

## Step 5: Run Database Migrations

```bash
# Make sure you're in the project directory
cd "D:\PROJECTS\Code Review and Documentation Bot"

# Activate virtual environment (if using one)
venv\Scripts\activate

# Run migrations
alembic upgrade head
```

## Step 6: Start the Application

```bash
python run.py
```

## Troubleshooting

### PostgreSQL service not running
- Open Services (`services.msc`)
- Find "postgresql-x64-XX" service
- Right-click → Start

### Connection refused error
- Check if PostgreSQL is running on port 5432
- Verify your password in `.env` file
- Check Windows Firewall settings

### Can't find psql command
- Add PostgreSQL bin directory to PATH:
  - Usually: `C:\Program Files\PostgreSQL\XX\bin`
  - Add to System Environment Variables → Path

### Forgot PostgreSQL password
- You can reset it using pgAdmin or by editing `pg_hba.conf` file

## Useful Commands

```bash
# Connect to PostgreSQL
psql -U postgres -d code_review_bot

# List all databases
psql -U postgres -l

# Check PostgreSQL version
psql --version

# Start PostgreSQL service (if stopped)
net start postgresql-x64-XX
```
