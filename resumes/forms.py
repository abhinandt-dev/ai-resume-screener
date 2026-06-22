from django import forms
from .models import Resume
from jobs.models import Job

class ResumeForm(forms.ModelForm):
    job = forms.ModelChoiceField(queryset=Job.objects.filter(is_active=True))

    class Meta:
        model = Resume
        fields = ['job','resume_file']