from django import forms

class ExternalScreeningForm(forms.Form):
    resume_file = forms.FileField(
        label="Upload Resume (PDF only)",
        help_text="Upload a PDF resume to analyze"
    )
    job_title = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'placeholder': 'e.g. Python Developer'})
    )
    job_description = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Paste the full job description here...',
            'rows': 8
        })
    )

    def clean_resume_file(self):
        file = self.cleaned_data.get('resume_file')
        if file:
            import os
            ext = os.path.splitext(file.name)[1].lower()
            if ext != '.pdf':
                raise forms.ValidationError("Only PDF files are allowed.")
            if file.size > 5 * 1024 * 1024:
                raise forms.ValidationError("File size must be under 5MB.")
        return file