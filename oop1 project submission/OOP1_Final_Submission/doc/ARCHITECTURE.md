# Architecture and OOP mapping

- **Abstraction:** `Person` and `User` are abstract base classes; `BaseRepository` defines the persistence contract.
- **Inheritance:** `Student`, `Lecturer`, `Admin`, `Registrar`, `StudentUser` inherit shared base behavior.
- **Polymorphism:** each `User.get_permissions()` returns a different permission set.
- **Encapsulation:** domain password hash is `_password_hash` with controlled property/setter access.
- **Separation of concerns:** UI calls services; services call repositories; repositories own parameterized SQL.
- **Persistence:** PostgreSQL foreign keys, uniqueness constraints, checks, generated columns and indexes.
