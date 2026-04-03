# A cost cutting masterpiece for companies.
import email
import sys
import requests
from io import BytesIO
from urllib.parse import urlparse, parse_qs
import random

if (len(sys.argv) <= 2):
    exit()


# Import smtplib for the actual sending function
import smtplib

from pypdf import PdfReader


def parse_google_docs_resume(gdocs_link):
    try:
        # Extract document ID from various Google Docs URL formats
        if "docs.google.com/document/d/" in gdocs_link:
            doc_id = gdocs_link.split("/d/")[1].split("/")[0]
        else:
            raise ValueError("Invalid Google Docs link format")
        
        # Convert to PDF export URL
        pdf_url = f"https://docs.google.com/document/d/{doc_id}/export?format=pdf"
        
        # Download the PDF
        response = requests.get(pdf_url, timeout=10)
        response.raise_for_status()
        
        # Read the PDF from memory
        pdf_file = BytesIO(response.content)
        reader = PdfReader(pdf_file)
        
        # Extract text from all pages
        full_text = ""
        if len(reader.pages) > 1: 
            return "\0"
        for page in reader.pages:
            full_text += page.extract_text() + "\n"
        return full_text
    except Exception as e:
        print(f"Error reading resume {e}. The Google Doc must be publicly shared.")
        


def vectorize_and_match(resume_text, job_desc_text):

    try:
        # Convert to lowercase and split into words
        resume_words = set(resume_text.lower().split())
        job_desc_words = set(job_desc_text.lower().split())
        
        # Filter words that are length 6 or longer (and contain only letters)
        resume_filtered = set(w for w in resume_words if len(w) >= 6 and w.isalpha())
        job_desc_filtered = set(w for w in job_desc_words if len(w) >= 6 and w.isalpha())
        
        # Find matching words
        matching_words = resume_filtered & job_desc_filtered
        
        # Check if at least 5 words match
        match_count = len(matching_words)
        is_match = match_count >= 5
        
        return {
            'match': is_match,
            'matching_words': sorted(list(matching_words)),
            'count': match_count
        }
    
    except Exception as e:
        print(f"Error during vectorization and matching: {e}")
        return {
            'match': False,
            'matching_words': [],
            'count': 0
        }



try:
    words = parse_google_docs_resume(sys.argv[1])
except Exception as e:
    print("Error: resume not readable")
    exit()

try:
    with open(sys.argv[2], 'r', encoding='utf-8') as f:
        job_words = f.read()
except Exception as e:
    print(f"Error reading job description file: {e}")
    exit()

if words is None:
    print("Error: Could not extract resume text")
    exit()

results = vectorize_and_match(words, job_words)
luck_of_the_draw = random.randint(1, 100)
# Default to acceptance message

message = "Dear Candidate, Congratulations! Your application has been moved forward. We were impressed by your qualifications and would like to proceed to the next stage of interview. Please stay tuned for further updates. Best regards, HR Team"

# Override with rejection if no match
if luck_of_the_draw < 21 or results['match'] is False or words == "\0":
    message = "Dear [Candidate First Name], Thank you for your interest in the [Position] role at [Company]. We appreciate the time and effort you invested in applying for this position. After careful consideration, we have decided not to move forward with your application at this time. We received a significant number of applications from qualified candidates like yourself, making this selection process extremely difficult. Due to the high volume of applications, we are not able to provide individual feedback to candidates. However, we do hope you'll stay connected with us and keep an eye on our future career opportunities. If a suitable position opens up again, we would be happy to hear from you and consider your application. If you have any feedback for us about our application process, we welcome your input as it helps us learn and improve! We sincerely appreciate your interest in [Company] and wish you all the best in your job search. Best regards, the AI bot reading your resume"




# Import the email modules we'll need
from email.message import EmailMessage

print(f"Match results: {results['count']} keywords matched (threshold: 5)")
if results['match']:
    print(f"ACCEPTED - Matching keywords: {results['matching_words'][:5]}")
else:
    print(f"REJECTED - Only {results['count']} matching keywords found")

print('\n')
print(message)

# Create a text/plain message
msg = EmailMessage()
msg.set_content(message)

# me == the sender's email address
# you == the recipient's email address
msg['Subject'] = f'Application Update'
msg['From'] = 'smadhus@umich.edu'
msg['To'] = sys.argv[3]

# Send the message via our own SMTP server.
try:
    s = smtplib.SMTP('localhost')
    s.send_message(msg)
    print(f"✓ Email sent to {sys.argv[3]}")
except Exception as e:
    print(f"Note: SMTP server not available ({e}). Email not sent.")
    print(f"Message would be sent to: {sys.argv[3]}")
    print(f"Subject: Application Update")
    print(f"Status: {'ACCEPTED' if results['match'] else 'REJECTED'}")
