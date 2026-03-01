"""
mysite/settings.py
==================
Central configuration for the entire Django project.
Django reads this file at startup to know:
  - which apps to load
  - how to connect to the database
  - where HTML templates live
  - security keys, etc.
"""

import os
from pathlib import Path

# Build paths relative to the project root folder.
# BASE_DIR = the folder that contains manage.py
BASE_DIR = Path(__file__).resolve().parent.parent

# ── Security ──────────────────────────────────────────────────────────────────
# SECRET_KEY is used to sign cookies and CSRF tokens.
# In production, load this from an environment variable; never commit it.
SECRET_KEY = 'django-insecure-ids-project-change-me-in-production'

# DEBUG=True shows detailed error pages. Set to False in production.
DEBUG = True

# ALLOWED_HOSTS: which hostnames can serve this app.
# '*' allows all (fine for local development).
ALLOWED_HOSTS = ['*']


# ── Installed Applications ────────────────────────────────────────────────────
# Django is modular. Each "app" is a self-contained feature.
# 'myapp' is OUR custom app that holds views, URLs, templates.
INSTALLED_APPS = [
    'django.contrib.admin',       # Admin panel at /admin/
    'django.contrib.auth',        # User authentication
    'django.contrib.contenttypes',
    'django.contrib.sessions',    # Session storage (we use this to pass data
                                  # between the multi-page detection form)
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'myapp',                      # ← OUR app
]

# ── Middleware ────────────────────────────────────────────────────────────────
# Middleware = functions that wrap every request/response.
# SecurityMiddleware → sets security headers
# SessionMiddleware  → enables request.session (critical for multi-step form)
# CsrfViewMiddleware → protects POST forms from cross-site attacks
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# ── URL Routing ───────────────────────────────────────────────────────────────
# Django starts URL resolution here.
ROOT_URLCONF = 'mysite.urls'


# ── Templates ─────────────────────────────────────────────────────────────────
# Tells Django how to find and render HTML files.
# APP_DIRS=True → look inside each app's 'templates/' subfolder automatically.
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],           # global template search paths (none needed here)
        'APP_DIRS': True,     # look in myapp/templates/ automatically
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'mysite.wsgi.application'


# ── Database ──────────────────────────────────────────────────────────────────
# We use SQLite — a simple file-based database, perfect for development.
# The file db.sqlite3 is auto-created in BASE_DIR on first migrate.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ── Sessions ──────────────────────────────────────────────────────────────────
# Sessions store temporary data per browser (like shopping carts).
# We use the database backend so session data survives server restarts.
# SESSION_ENGINE = 'django.contrib.sessions.backends.db'  # default
SESSION_COOKIE_AGE = 3600   # session expires after 1 hour (seconds)


# ── Static Files (CSS, JavaScript, Images) ───────────────────────────────────
# STATIC_URL is the URL prefix for serving CSS/JS files.
STATIC_URL = '/static/'

# Python / Django version defaults
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
