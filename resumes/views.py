from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Resume
from .forms import ResumeForm

@login_required
def resume_list(request):
    if request.user.role == 'candidate':
        resumes = Resume.objects.filter(candidate=request.user).order_by('-uploaded_at')
        return render(request, 'resumes/resume_list.html', {'resumes': resumes})
    else:
        # employer sees nothing here — they use the jobs view
        return redirect('job-list')

@login_required
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.candidate = request.user
            resume.save()
            return redirect('resume-list')
    else:
        job_id = request.GET.get('job')
        form = ResumeForm(initial={'job': job_id} if job_id else {})
    return render(request, 'resumes/upload_resume.html', {'form': form})