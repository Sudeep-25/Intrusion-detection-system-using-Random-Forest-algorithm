"""
mysite/urls.py
==============
ROOT URL configuration — the project-level router.

Django matches incoming URLs top-to-bottom through this list.
We delegate all URLs to myapp/urls.py by including it here.

Pattern:
  http://127.0.0.1:8000/        → index (login page)
  http://127.0.0.1:8000/admin/  → Django admin panel
  Everything else                → handled by myapp/urls.py
"""

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Django's built-in admin panel (register models in myapp/admin.py)
    path('admin/', admin.site.urls),

    # Hand off ALL other URL patterns to our app's url file.
    # include() lets us keep app URLs organised inside the app itself.
    path('', include('myapp.urls')),
]
