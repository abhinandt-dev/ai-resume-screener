from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from resumes.models import Resume
from .models import Screening
from .utils import extract_text_from_pdf, screen_resume

@login_required
def screen_resume_view(request, resume_id):
    # Step 1: fetch the resume from the database
    resume = get_object_or_404(Resume, id=resume_id)

    # Step 2: get the full path of the PDF file on disk
    pdf_path = resume.resume_file.path

    # Step 3: extract text from the PDF
    resume_text = extract_text_from_pdf(pdf_path)

    # Step 4: get job details from the resume's linked job
    job_title = resume.job.title
    job_description = resume.job.description

    # Step 5: call Gemini
    raw_response = screen_resume(resume_text, job_title, job_description)

    # Step 6: parse Gemini's response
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

    # Step 7: save to database
    screening, created = Screening.objects.update_or_create(
        resume=resume,
        defaults={'score': score, 'feedback': feedback}
    )

    # Step 8: render the template
    return render(request, 'screening/result.html', {
        'resume': resume,
        'score': score,
        'feedback': feedback,
    })