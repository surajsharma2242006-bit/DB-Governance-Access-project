# DB Access Governance

A Flask and MySQL database access governance management system based on the provided project overview.

## Features

- Administrator login
- User and department management
- Database resource inventory
- Access request approval and rejection
- Permanent and temporary access grants
- Grant revocation
- Security risk monitoring
- Audit log review
- Dashboard metrics

## Run locally

1. Install Python 3.10 or newer.
2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Start the application:

   ```powershell
   python app.py
   ```

4. Open `http://127.0.0.1:5000`.

## Login

- Email: `suraj.sharma@company.com`
- Password: `admin123`

## MySQL setup

1. Create/import the database using:

   ```powershell
   mysql -u root -p < schema.sql
   ```

2. Set `DATABASE_URL` to a MySQL connection string:

   ```powershell
   $env:DATABASE_URL="mysql+pymysql://root:password@localhost:3306/db_access_governance"
   $env:SECRET_KEY="replace-with-a-random-secret"
   python app.py
   ```

Without `DATABASE_URL`, the application uses a local SQLite database for convenient development. SQLAlchemy creates the tables automatically.
