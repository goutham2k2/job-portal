from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import Company, JobPosting, Applicant, Application
from .serializers import CompanySerializer, JobPostingSerializer, ApplicantSerializer, ApplicationSerializer
import PyPDF2
import io
import json

# Placeholder for the resume parsing logic.
# This function will extract text and simple keywords from a PDF file.
def parse_resume(resume_file):
    try:
        reader = PyPDF2.PdfReader(resume_file)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        
        # A simple list of keywords to match.
        skill_keywords = ['Python', 'Django', 'React', 'JavaScript', 'MySQL', 'NLP', 'Data Analysis']
        skills_found = [keyword for keyword in skill_keywords if keyword.lower() in text.lower()]
        
        return {"raw_text": text, "skills": skills_found}
    except Exception as e:
        return {"error": str(e), "skills": []}

# ViewSet for the Company model.
# Allows companies to manage their profiles (create, retrieve, update, delete).
class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    # Ensures a company can only edit its own profile.
    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)
    
    # Automatically links the created company to the logged-in user.
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

# ViewSet for the JobPosting model.
# Companies can create/edit jobs, and everyone can view approved jobs.
class JobPostingViewSet(viewsets.ModelViewSet):
    queryset = JobPosting.objects.filter(is_approved=True)
    serializer_class = JobPostingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # Admins can see all jobs, companies can see their own jobs,
        # and applicants can only see approved jobs.
        if self.request.user.is_staff:
            return JobPosting.objects.all()
        return self.queryset

    # Automatically links the job to the company of the logged-in user.
    def perform_create(self, serializer):
        company = Company.objects.get(user=self.request.user)
        serializer.save(company=company)

# ViewSet for the Applicant model.
# Allows applicants to manage their profile.
class ApplicantViewSet(viewsets.ModelViewSet):
    queryset = Applicant.objects.all()
    serializer_class = ApplicantSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

# ViewSet for the Application model.
# Applicants can create applications, and companies can view applications for their jobs.
class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # A company can see applications for their jobs.
        if hasattr(self.request.user, 'company'):
            company = Company.objects.get(user=self.request.user)
            return self.queryset.filter(job_posting__company=company)
        # An applicant can only see their own applications.
        if hasattr(self.request.user, 'applicant'):
            applicant = Applicant.objects.get(user=self.request.user)
            return self.queryset.filter(applicant=applicant)
        return self.queryset.none()

# Custom view to handle resume file uploads and parsing.
class ResumeParseView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):
        # Get the applicant instance for the current user.
        try:
            applicant = Applicant.objects.get(user=request.user)
        except Applicant.DoesNotExist:
            return Response({"error": "Applicant profile not found."}, status=status.HTTP_404_NOT_FOUND)

        # Ensure a file was uploaded.
        if 'resume' not in request.FILES:
            return Response({"error": "No resume file provided."}, status=status.HTTP_400_BAD_REQUEST)
        
        resume_file = request.FILES['resume']
        
        # Save the file to the applicant's profile.
        applicant.resume.save(resume_file.name, resume_file)
        
        # Parse the resume to extract skills.
        parsed_data = parse_resume(resume_file)
        
        if parsed_data.get('error'):
            return Response({"error": f"Failed to parse resume: {parsed_data['error']}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # Update the applicant's skills in the database.
        applicant.skills = json.dumps(parsed_data['skills']) # Store as JSON string
        applicant.save()
        
        return Response({"message": "Resume uploaded and parsed successfully.", "skills": parsed_data['skills']}, status=status.HTTP_200_OK)
