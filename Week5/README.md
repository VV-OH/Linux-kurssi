Week 5 - CI/CD Chat Application

This project implements a Flask-based chat application running with a local Ollama language model and a MariaDB database.

Features:

    Flask + Gunicorn web application
    Local LLM using Ollama
    MariaDB conversation storage
    Nginx reverse proxy under /viikko5/
    Systemd service running as a dedicated non-login user
    Environment file for secrets
    GitHub Actions CI pipeline (flake8 + pytest)
    Automatic deployment to the server after successful tests
    Health endpoint exposing the currently deployed commit SHA

Repository contents:

    Application source code
    Automated tests
    GitHub Actions workflows
    Nginx configuration
    Systemd service configuration
    Database schema
    Deployment automation
