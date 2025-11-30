from rest_framework import serializers
from .models import Company, JobPosting, Applicant, Application
from django.contrib.auth.models import User

# Serializer for the built-in Django User model.
# This is useful for handling authentication and user-related data.
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

# Serializer for the Company model.
# It includes the related User data using the nested UserSerializer.
class CompanySerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Company
        fields = ['id', 'user', 'name', 'description']

# Serializer for the JobPosting model.
# We use a nested serializer for the company to show company details
# when a job posting is retrieved.
class JobPostingSerializer(serializers.ModelSerializer):
    company = CompanySerializer(read_only=True)

    class Meta:
        model = JobPosting
        fields = ['id', 'company', 'title', 'description', 'location', 'skills_required', 'is_approved']

# Serializer for the Applicant model.
# The 'resume' field is specifically for file uploads.
class ApplicantSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Applicant
        fields = ['id', 'user', 'skills', 'resume']

# Serializer for the Application model.
# It includes nested serializers for both JobPosting and Applicant,
# providing a complete view of a single application.
class ApplicationSerializer(serializers.ModelSerializer):
    job_posting = JobPostingSerializer(read_only=True)
    applicant = ApplicantSerializer(read_only=True)

    class Meta:
        model = Application
        fields = ['id', 'job_posting', 'applicant', 'status']
