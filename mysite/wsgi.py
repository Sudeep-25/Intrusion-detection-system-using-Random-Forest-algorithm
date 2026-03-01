"""
mysite/wsgi.py
==============
WSGI = Web Server Gateway Interface.
This file is the entry point when deploying to a production server
(e.g., Gunicorn, uWSGI, Apache mod_wsgi).
For local development, 'python manage.py runserver' handles this automatically.
"""
import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
application = get_wsgi_application()
