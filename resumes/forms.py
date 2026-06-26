from django import forms
from .models import Resume
from jobs.models import Job
import os

class ResumeForm(forms.ModelForm):
    job = forms.ModelChoiceField(queryset=Job.objects.filter(is_active=True))

    class Meta:
        model = Resume
        fields = ['job', 'resume_file']

    def clean_resume_file(self):
        file = self.cleaned_data.get('resume_file')
        if file:
            ext = os.path.splitext(file.name)[1].lower()
            if ext != '.pdf':
                raise forms.ValidationError("Only PDF files are allowed. Please upload a .pdf file.")
            if file.size > 5 * 1024 * 1024:  # 5MB limit
                raise forms.ValidationError("File size must be under 5MB.")
        return file