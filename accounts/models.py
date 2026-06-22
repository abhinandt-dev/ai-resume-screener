from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    EMPLOYER = 'employer'
    CANDIDATE = 'candidate'

    ROLE_CHOICES = [
        (EMPLOYER,'Employer'),
        (CANDIDATE,'Candidate'),
    ]

    role = models.CharField(max_length=20,choices=ROLE_CHOICES)
