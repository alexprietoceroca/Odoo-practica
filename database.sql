CREATE DATABASE erp_contactos;
\c erp_contactos;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(200) NOT NULL
);

CREATE TABLE contactos (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120),
    phone VARCHAR(20),
    mobile VARCHAR(20),
    company VARCHAR(100),
    title VARCHAR(100),
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE
);