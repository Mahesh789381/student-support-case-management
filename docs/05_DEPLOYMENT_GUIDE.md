# Deployment Guide

Project: Student Support Case Management System
Module: COM7033 Secure Software Development
SSDLC stage: Deployment

## 1. Purpose

This guide explains how to set up the application securely, first for local
development and then for a production style deployment. It also covers an optional
container based setup.

## 2. Prerequisites

- Python 3.11 or newer.
- Git.
- Access to a server for production, or Docker for the container option.

## 3. Local development setup

1. Clone the repository.
   ```
   git clone https://github.com/Mahesh789381/student-support-case-management.git
   cd student-support-case-management
   ```

2. Create and activate a virtual environment.

   Windows PowerShell:
   ```
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

   Linux or macOS:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies.
   ```
   pip install -r requirements.txt
   ```

4. Create the environment file. Copy .env.example to .env and generate the keys.
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Put the first value in SECRET_KEY and the second in FIELD_ENCRYPTION_KEY.

5. Optional: seed demo data.
   ```
   python seed.py
   ```

6. Run the development server.
   ```
   python run.py
   ```

## 4. Production deployment

The built in Flask server is for development only. For production use a dedicated
WSGI server.

1. Set the environment variables securely on the server rather than in a file in
   the project. Set SESSION_COOKIE_SECURE to 1 so the session cookie is only sent
   over HTTPS.

2. Install a production server such as waitress (Windows friendly) or gunicorn
   (Linux).
   ```
   pip install waitress
   waitress-serve --port=8000 "app:create_app()"
   ```

3. Put a reverse proxy such as Nginx in front of the application and terminate
   HTTPS there with a valid certificate. Only expose the HTTPS port.

4. Secure the database files. Store them outside the web root, restrict file
   permissions to the application user, and back them up regularly.

5. Protect the keys. SECRET_KEY and FIELD_ENCRYPTION_KEY should come from a
   secrets manager or a protected environment, never from source control. Losing
   FIELD_ENCRYPTION_KEY makes the encrypted fields unreadable, so it must be
   backed up safely.

## 5. Secure configuration checklist

| Item | Setting |
|------|---------|
| HTTPS only | Reverse proxy with a valid certificate |
| Secure cookie | SESSION_COOKIE_SECURE set to 1 |
| Secret key | Strong random value from the environment |
| Encryption key | Stored in a secrets manager, backed up |
| Database files | Outside web root, restricted permissions, backed up |
| Debug mode | Off in production |
| Dependencies | Kept up to date and scanned for known issues |

## 6. Optional container deployment

A simple container setup keeps the environment consistent. An example Dockerfile:

```
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt waitress
COPY . .
EXPOSE 8000
CMD ["waitress-serve", "--port=8000", "app:create_app()"]
```

Build and run, passing the secrets as environment variables rather than baking
them into the image:

```
docker build -t student-support .
docker run -p 8000:8000 -e SECRET_KEY=... -e FIELD_ENCRYPTION_KEY=... student-support
```

The database files should be mounted as a volume so data survives container
restarts.

## 7. Maintenance

- Apply dependency updates regularly.
- Review the audit log for unusual activity.
- Test backups by restoring them occasionally.
