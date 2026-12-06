# Provision the first Admin securely

Public registration deliberately cannot create an Admin. After creating the database and running `python database.py`, generate a bcrypt hash locally:

```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'REPLACE_WITH_A_LONG_PASSWORD'.encode(), bcrypt.gensalt()).decode())"
```

Then connect to `university_system_db` with a trusted PostgreSQL administrator and insert the first Admin:

```sql
INSERT INTO people(full_name, username, email, phone, password_hash, role, status)
VALUES (
  'System Administrator',
  'sysadmin',
  'admin@example.org',
  NULL,
  'PASTE_THE_BCRYPT_HASH_HERE',
  'Admin',
  'Approved'
);
```

Replace the sample identity and email with the institution's authorized administrator. Do not commit the hash or password to Git. Delete or rotate the temporary credential after first sign-in.
