from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from resumes.models import Resume
from .models import Screening
from .utils import extract_text_from_pdf, screen_resume
from .forms import ExternalScreeningForm


@login_required
def screen_resume_view(request, resume_id):
    resume = get_object_or_404(Resume, id=resume_id)
    pdf_path = resume.resume_file.path
    
    # Step 1: Extract text from PDF
    try:
        resume_text = extract_text_from_pdf(pdf_path)
    except Exception as e:
        messages.error(request, "Could not read the PDF file. Please make sure it's a valid, text-based PDF.")
        return render(request, 'screening/result.html', {
            'resume': resume,
            'score': 0,
            'feedback': 'PDF could not be read.',
            'error': True
        })

    # Check if PDF had extractable text
    if not resume_text.strip():
        messages.error(request, "This PDF appears to have no readable text. Please re-export it as a proper text-based PDF.")
        return render(request, 'screening/result.html', {
            'resume': resume,
            'score': 0,
            'feedback': 'No text could be extracted from this PDF.',
            'error': True
        })

    # Step 2: Get job details
    job_title = resume.job.title
    job_description = resume.job.description

    # Step 3: Call Groq API
    try:
        raw_response = screen_resume(resume_text, job_title, job_description)
    except Exception as e:
        messages.error(request, "AI screening is temporarily unavailable. Please try again in a moment.")
        return render(request, 'screening/result.html', {
            'resume': resume,
            'score': 0,
            'feedback': 'AI screening failed. Please try again.',
            'error': True
        })

    # Step 4: Parse response
    score = 0.0
    feedback = ""

    for line in raw_response.splitlines():
        if line.startswith("SCORE:"):
            try:
                score = float(line.replace("SCORE:", "").strip())
            except ValueError:
                score = 0.0
        elif line.startswith("FEEDBACK:"):
            feedback = line.replace("FEEDBACK:", "").strip()

    # Step 5: Save to database
    screening, created = Screening.objects.update_or_create(
        resume=resume,
        defaults={'score': score, 'feedback': feedback}
    )

    # Step 6: Render result
    return render(request, 'screening/result.html', {
        'resume': resume,
        'score': score,
        'feedback': feedback,
        'error': False
    })


@login_required
def analyze_resume(request):
    if request.method == 'POST':
        form = ExternalScreeningForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.cleaned_data['resume_file']
            job_title = form.cleaned_data['job_title']
            job_description = form.cleaned_data['job_description']

            # Save file temporarily to extract text
            import tempfile
            import os
            with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                for chunk in uploaded_file.chunks():
                    tmp.write(chunk)
                tmp_path = tmp.name

            # Extract text
            try:
                resume_text = extract_text_from_pdf(tmp_path)
            except Exception:
                messages.error(request, "Could not read the PDF file.")
                os.unlink(tmp_path)
                return render(request, 'screening/analyze.html', {'form': form})
            finally:
                os.unlink(tmp_path) if os.path.exists(tmp_path) else None

            if not resume_text.strip():
                messages.error(request, "This PDF has no readable text. Please re-export it.")
                return render(request, 'screening/analyze.html', {'form': form})

            # Call Groq API
            try:
                raw_response = screen_resume(resume_text, job_title, job_description)
            except Exception:
                messages.error(request, "AI screening temporarily unavailable. Please try again.")
                return render(request, 'screening/analyze.html', {'form': form})

            # Parse response
            score = 0.0
            feedback = ""
            for line in raw_response.splitlines():
                if line.startswith("SCORE:"):
                    try:
                        score = float(line.replace("SCORE:", "").strip())
                    except ValueError:
                        score = 0.0
                elif line.startswith("FEEDBACK:"):
                    feedback = line.replace("FEEDBACK:", "").strip()

            return render(request, 'screening/analyze_result.html', {
                'job_title': job_title,
                'score': score,
                'feedback': feedback,
                'error': False
            })
    else:
        form = ExternalScreeningForm()

    return render(request, 'screening/analyze.html', {'form': form})