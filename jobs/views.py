from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Job
from .forms import JobForm
from resumes.models import Resume

def home(request):
    return render(request, 'jobs/home.html')

@login_required
def job_list(request):
    if request.user.role == 'employer':
        # employers see only their own posted jobs
        jobs = Job.objects.filter(posted_by=request.user, is_active=True).order_by('-created_at')
        return render(request, 'jobs/employer_jobs.html', {'jobs': jobs})
    else:
        # candidates see all active jobs
        jobs = Job.objects.filter(is_active=True).order_by('-created_at')
        return render(request, 'jobs/job_list.html', {'jobs': jobs})

@login_required
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id, is_active=True)
    return render(request, 'jobs/job_detail.html', {'job': job})

@login_required
def job_applicants(request, job_id):
    job = get_object_or_404(Job, id=job_id, posted_by=request.user)
    resumes = Resume.objects.filter(job=job).order_by('-uploaded_at')
    return render(request, 'jobs/job_applicants.html', {'job': job, 'resumes': resumes})

@login_required
def post_job(request):
    if request.user.role != 'employer':
        messages.error(request, "Only employers can post jobs.")
        return redirect('job-list')

    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = request.user
            job.save()
            return redirect('job-list')
    else:
        form = JobForm()
    return render(request, 'jobs/post_job.html', {'form': form})