# Deployment checklist

Before a university uses real student records:

- [ ] Use a dedicated PostgreSQL role with only required permissions; do not run the app as the PostgreSQL superuser.
- [ ] Set a strong database password in `.env`; keep `.env` out of Git and restrict file permissions.
- [ ] Change the demo Admin password immediately or do not run the demo seed.
- [ ] Back up PostgreSQL daily and test restoration.
- [ ] Store university logos and generated exports in access-controlled directories.
- [ ] Review the sample grade-point scale and academic progression rules with the university Registrar.
- [ ] Review privacy, retention, consent and access policies against local law.
- [ ] Configure database TLS for remote deployments.
- [ ] Test role boundaries with separate Admin, Registrar, Lecturer and Student accounts.
- [ ] Run the application against a staging database before production.

This desktop starter is not a substitute for a security audit or institutional policy approval.
