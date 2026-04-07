from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    ROLE_TENANT = 'tenant'
    ROLE_AGENT = 'agent'
    ROLE_CHOICES = [
        (ROLE_TENANT, 'Tenant'),
        (ROLE_AGENT, 'Agent / Owner'),
    ]

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_TENANT)
    phone = models.CharField(max_length=20, blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email

    @property
    def is_agent(self):
        return self.role == self.ROLE_AGENT

    @property
    def full_name(self):
        return self.get_full_name() or self.email
