from django.shortcuts import render, redirect
from django.conf import settings
import os

# Define your keywords for ATS analysis
KEYWORDS = ['Python', 'Django', 'JavaScript', 'React', 'HTML', 'CSS', 'SQL', 'Git', 'AWS']

def upload_resume(request):
    """
    Handles the resume upload page.
    """
    if request.method == 'POST' and request.FILES.get('resume'):
        resume_file = request.FILES['resume']

        # Ensure media folder exists
        os.makedirs(settings.MEDIA_ROOT, exist_ok=True)

        # Save uploaded file
        save_path = os.path.join(settings.MEDIA_ROOT, resume_file.name)
        with open(save_path, 'wb+') as f:
            for chunk in resume_file.chunks():
                f.write(chunk)

        # Redirect to result page with filename
        return redirect(f'/result/?file={resume_file.name}')

    # GET request → show upload page
    return render(request, 'upload.html')


def result(request):
    """
    Displays resume analysis results.
    """
    file_name = request.GET.get('file')
    if not file_name:
        return redirect('upload')  # No file → go back to upload

    file_path = os.path.join(settings.MEDIA_ROOT, file_name)
    preview_text = ""
    word_count = 0
    found_keywords = []

    # Read the uploaded resume
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            preview_text = f.read()
            word_count = len(preview_text.split())
            # Find matching keywords
            found_keywords = [kw for kw in KEYWORDS if kw.lower() in preview_text.lower()]

    # Calculate simple ATS score: % of keywords found
    ats_score = int(len(found_keywords) / len(KEYWORDS) * 100) if KEYWORDS else 0

    context = {
        'file_path': f"{settings.MEDIA_URL}{file_name}",  # For preview/link
        'preview': preview_text[:2000],  # show first 2000 chars
        'word_count': word_count,
        'found_keywords': found_keywords,
        'ats_score': ats_score,
    }

    return render(request, 'result.html', context)
