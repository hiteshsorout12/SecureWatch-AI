-- Run this once against your existing SecureWatch database if it was
-- created before Google sign-in was added.
--
-- New/fresh databases don't need this: models/user.py already includes
-- google_id, so Base.metadata.create_all() creates it correctly on a
-- brand new database.
--
-- Usage (adjust connection details to match your .env):
--   psql -U <DB_USER> -h <DB_HOST> -p <DB_PORT> -d <DB_NAME> -f migrations/add_google_id.sql
 
ALTER TABLE users ADD COLUMN IF NOT EXISTS google_id VARCHAR(255) UNIQUE;
 