-- DCOMP 114 Database Systems Project
-- Create the project database once, before running 01_schema.sql.
-- Execute this script while connected to the default "postgres" database.
-- Do not run it if student_management_system_db already exists.
-- CREATE DATABASE cannot run inside a transaction block.

CREATE DATABASE student_management_system_db
    WITH OWNER = postgres
         ENCODING = 'UTF8'
         TEMPLATE = template0;
