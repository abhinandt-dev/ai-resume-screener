from django.db import models
from resumes.models import Resume
# Create your models here.
class Screening(models.Model):
    resume = models.OneToOneField(Resume, on_delete=models.CASCADE)
    score = models.FloatField(default=0.0)
    feedback = models.TextField()
    screened_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.resume.candidate.username} - {self.score}%"