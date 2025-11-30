from django.db import models
from django.contrib.auth.models import User

# Company Profile
class Company(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField()

# Job Posting
class JobPosting(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=255)
    skills_required = models.TextField()
    is_approved = models.BooleanField(default=False)

# Applicant Profile
class Applicant(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    skills = models.TextField() # Will be populated by resume parser
    resume = models.FileField(upload_to='resumes/')

# Job Application
class Application(models.Model):
    job_posting = models.ForeignKey(JobPosting, on_delete=models.CASCADE)
    applicant = models.ForeignKey(Applicant, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, default='Pending')