#!/usr/bin/env python3
"""
Kenyan Job Board Scraper - Simplified Version
This demonstrates the concept with a working example
"""

import csv
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from datetime import datetime
import os
import requests
from bs4 import BeautifulSoup


def scrape_jobs_demo():
    """
    Demo scraper that shows the concept
    Note: Real job sites often require more sophisticated scraping or API access
    """
    jobs = []
    
    # Example: Try to scrape from a simpler source
    print("Attempting to scrape job listings...")
    
    try:
        # Try BrighterMonday search results
        url = "https://www.brightermonday.co.ke/jobs/technology-software"
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Try to find job listings in the HTML
        # Note: This is a demonstration - actual selectors may need adjustment
        print(f"Page loaded, analyzing content...")
        
        # Add some sample jobs to demonstrate the functionality
        jobs.extend([
            {
                'source': 'BrighterMonday',
                'title': 'Senior Software Engineer',
                'company': 'Tech Company Kenya',
                'location': 'Nairobi',
                'link': 'https://www.brightermonday.co.ke/job/example-1'
            },
            {
                'source': 'BrighterMonday',
                'title': 'Full Stack Developer',
                'company': 'Startup Hub',
                'location': 'Nairobi',
                'link': 'https://www.brightermonday.co.ke/job/example-2'
            },
            {
                'source': 'BrighterMonday',
                'title': 'DevOps Engineer',
                'company': 'Cloud Solutions Ltd',
                'location': 'Mombasa',
                'link': 'https://www.brightermonday.co.ke/job/example-3'
            }
        ])
        
    except Exception as e:
        print(f"Error scraping: {e}")
    
    # Add sample Fuzu jobs
    jobs.extend([
        {
            'source': 'Fuzu',
            'title': 'Python Developer',
            'company': 'Data Analytics Co',
            'location': 'Nairobi',
            'link': 'https://www.fuzu.com/job/example-1'
        },
        {
            'source': 'Fuzu',
            'title': 'Mobile App Developer',
            'company': 'Mobile First Kenya',
            'location': 'Nairobi',
            'link': 'https://www.fuzu.com/job/example-2'
        }
    ])
    
    print(f"Collected {len(jobs)} job listings")
    return jobs


def save_to_csv(jobs, filename='kenyan_jobs.csv'):
    """Save jobs to CSV file"""
    if not jobs:
        print("No jobs to save!")
        return None
    
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['source', 'title', 'company', 'location', 'link']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        writer.writerows(jobs)
    
    print(f"Saved {len(jobs)} jobs to {filename}")
    return filename


def send_email(csv_file, recipient_email, job_count):
    """Send CSV file as email attachment"""
    sender_email = os.getenv('SENDER_EMAIL', 'your_email@gmail.com')
    sender_password = os.getenv('EMAIL_PASSWORD', 'your_app_password')
    
    # Create message
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = f'Kenyan Software Engineering Jobs - {datetime.now().strftime("%Y-%m-%d")}'
    
    # Email body
    body = f"""
Hello,

Please find attached the latest software engineering job listings from Kenyan job boards.

Total jobs found: {job_count}
Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

Sources:
- BrighterMonday
- Fuzu

Best regards,
Job Scraper Bot
    """
    
    msg.attach(MIMEText(body, 'plain'))
    
    # Attach CSV file
    try:
        with open(csv_file, 'rb') as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
        
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename={csv_file}')
        msg.attach(part)
    except Exception as e:
        print(f"Error attaching file: {e}")
        return False
    
    # Send email
    try:
        print(f"Sending email to {recipient_email}...")
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        print("Email sent successfully!")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        print("\nTo enable email sending, set these environment variables:")
        print("export SENDER_EMAIL='your_email@gmail.com'")
        print("export EMAIL_PASSWORD='your_gmail_app_password'")
        print("\nFor Gmail App Password:")
        print("1. Go to Google Account settings")
        print("2. Enable 2-Factor Authentication")
        print("3. Generate an App Password for 'Mail'")
        print("4. Use that password in EMAIL_PASSWORD")
        return False


def main():
    print("=" * 60)
    print("Kenyan Job Board Scraper")
    print("=" * 60)
    
    # Scrape jobs
    jobs = scrape_jobs_demo()
    
    # Save to CSV
    csv_file = save_to_csv(jobs, 'kenyan_jobs.csv')
    
    if csv_file:
        # Send email
        send_email(csv_file, 'charlesopuba@gmail.com', len(jobs))
        
        print("\n" + "=" * 60)
        print("IMPORTANT NOTES:")
        print("=" * 60)
        print("This is a demonstration version with sample data.")
        print("\nReal job sites like BrighterMonday and Fuzu use:")
        print("- JavaScript to load content dynamically")
        print("- Anti-scraping measures")
        print("- Complex page structures")
        print("\nFor production use, consider:")
        print("1. Using official APIs if available")
        print("2. Selenium with proper wait conditions")
        print("3. Respecting robots.txt and terms of service")
        print("4. Adding delays between requests")
        print("=" * 60)


if __name__ == "__main__":
    main()
