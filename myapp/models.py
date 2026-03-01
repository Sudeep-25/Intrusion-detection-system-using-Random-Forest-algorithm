"""
myapp/models.py
===============
Django models define database tables using Python classes.
Each class = one table; each class attribute = one column.

WHY models?
  Instead of writing raw SQL (CREATE TABLE, INSERT INTO …),
  Django's ORM (Object-Relational Mapper) does it for you.

We define three models matching the ER diagram in the project report:
  1. DetectionRecord  — stores each intrusion detection result
  2. SystemLog        — audit trail of user actions
  3. (User model is provided by django.contrib.auth — no need to rewrite it)

Run 'python manage.py makemigrations && python manage.py migrate'
to create the actual database tables from these class definitions.
"""

from django.db import models
from django.utils import timezone


class DetectionRecord(models.Model):
    """
    Stores the result of each attack detection request.

    Fields map to the Attack Record entity in the ER diagram:
      attack_id   → AutoField (auto-incremented primary key)
      timestamp   → when the detection ran
      attack_type → model's prediction: dos / probe / r2l / u2r / normal
      source_ip   → optional: IP address from the input form (future feature)
      status      → 'detected' or 'normal'
    """

    ATTACK_CHOICES = [
        ('normal', 'Normal'),
        ('dos',    'Denial of Service (DoS)'),
        ('probe',  'Probe'),
        ('r2l',    'Remote to Local (R2L)'),
        ('u2r',    'User to Root (U2R)'),
    ]

    timestamp   = models.DateTimeField(default=timezone.now)
    attack_type = models.CharField(max_length=20, choices=ATTACK_CHOICES)
    source_ip   = models.GenericIPAddressField(null=True, blank=True)
    status      = models.CharField(max_length=20, default='detected')
    # Store the raw input features as JSON for audit purposes
    raw_input   = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp']   # most recent first
        verbose_name = 'Detection Record'

    def __str__(self):
        return f"[{self.timestamp:%Y-%m-%d %H:%M}] {self.attack_type.upper()}"


class SystemLog(models.Model):
    """
    Audit log — records every significant user action.
    Useful for tracking who ran detections and when.
    """

    ACTION_CHOICES = [
        ('login',     'User Login'),
        ('logout',    'User Logout'),
        ('detect',    'Detection Run'),
        ('dashboard', 'Dashboard Viewed'),
    ]

    username  = models.CharField(max_length=150)
    action    = models.CharField(max_length=20, choices=ACTION_CHOICES)
    timestamp = models.DateTimeField(default=timezone.now)
    detail    = models.TextField(blank=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.username} — {self.action} @ {self.timestamp:%H:%M:%S}"
