#!/usr/bin/env python
"""
manage.py — Django's command-line utility.
This is the entry point for all Django management commands.

Usage examples:
  python manage.py runserver        → start the development web server
  python manage.py migrate          → apply database migrations
  python manage.py createsuperuser  → create an admin account
"""
import os
import sys


def main():
    # Tell Python which settings module to use
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Make sure it is installed:\n"
            "  pip install django"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
