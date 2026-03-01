"""
myapp/urls.py
=============
App-level URL patterns — maps URL paths to view functions.

URL Pattern          HTTP Methods   View Function   Purpose
──────────────────── ────────────── ─────────────── ──────────────────────────
/                    GET, POST      index           Login page
/dashboard/          GET, POST      dashboard       Data insights + start button
/detect/step1/       GET, POST      detect_step1    Input form: features 1–12
/detect/step2/       GET, POST      detect_step2    Input form: features 13–24
/detect/step3/       GET, POST      detect_step3    Input form: features 25–30 + result
/history/            GET            history         Past detection results
"""

from django.urls import path
from . import views

urlpatterns = [
    # Login / logout
    path('',                  views.index,       name='index'),
    path('logout/',           views.logout_view, name='logout'),

    # Dashboard with KDD dataset insights
    path('dashboard/',        views.dashboard,   name='dashboard'),

    # Multi-step detection form
    # We keep the original names (home, home_2, home_3) for compatibility
    # with the project report, but organise them under /detect/
    path('home',              views.home,        name='home'),
    path('home_2',            views.home_2,      name='home_2'),
    path('home_3',            views.home_3,      name='home_3'),

    # Detection history
    path('history/',          views.history,     name='history'),
]
