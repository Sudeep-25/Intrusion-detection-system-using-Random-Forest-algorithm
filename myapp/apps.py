"""
myapp/apps.py
=============
AppConfig registers this app with Django.
Django uses this to find migrations, signals, and ready() hooks.
"""
from django.apps import AppConfig


class MyappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'myapp'
    verbose_name = 'Intrusion Detection App'
