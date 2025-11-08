#!/usr/bin/env python3
"""
Kenyan Job Board Scraper
Scrapes software engineering jobs from BrighterMonday and Fuzu
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import csv
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import time
from datetime import datetime
import os


class JobScraper:
    def __init__(self):
        self.jobs = []
        self.driver = None
        
    def setup_driver(self):
        """Setup Selenium WebDriver with Chrome"""
        if self.driver:
            return
            
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("Chrome driver initialized successfully")
        except Exception as e:
            print(f"Error initializing Chrome driver: {e}")
            print("Make sure Chrome and chromedriver are installed")
            raise
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def scrape_brightermonday(self, max_pages=3):
        """Scrape BrighterMonday for software engineering jobs"""
        print("Scraping BrighterMonday...")
        self.setup_driver()
        base_url = "https://www.brightermonday.co.ke/jobs/technology-software"
        
        for page in range(1, max_pages + 1):
            try:
                url = f"{base_url}?page={page}" if page > 1 else base_url
                self.driver.get(url)
                
                # Wait for content to load
                time.sleep(3)
                
                # Get page source and parse with BeautifulSoup
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                
                # Try multiple selectors
                job_listings = (
                    soup.find_all('div', class_=lambda x: x and 'job' in str(x).lower()) or
                    soup.find_all('article') or
                    soup.find_all('div', attrs={'data-job-id': True})
                )
                
                # Look for job links as fallback - filter for actual job postings
                if not job_listings:
                    # Look for links that contain job IDs or specific job patterns
                    links = soup.find_all('a', href=lambda x: x and '/job/' in str(x) and not '/jobs/' in str(x))
                    
                    # If no /job/ links, try other patterns
                    if not links:
                        links = soup.find_all('a', href=lambda x: x and 'job' in str(x).lower())
                    
                    seen_urls = set()
                    job_count = 0
                    
                    if links:
                        for link in links:
                            try:
                                href = link.get('href', '')
                                if not href or href in seen_urls:
                                    continue
                                
                                # Skip category pages and navigation links
                                skip_patterns = ['/jobs/', '/job-seeker', '/discover', '/account', 
                                               'create', 'advice', 'news', 'search']
                                if any(pattern in href for pattern in skip_patterns):
                                    continue
                                
                                title = link.get_text(strip=True)
                                
                                # Filter out non-job titles
                                if not title or len(title) < 10 or len(title) > 150:
                                    continue
                                if any(word in title.lower() for word in ['post a job', 'sign in', 'register', 'browse']):
                                    continue
                                
                                if not href.startswith('http'):
                                    href = 'https://www.brightermonday.co.ke' + href
                                
                                seen_urls.add(href)
                                
                                # Try to find company and location nearby
                                parent = link.parent
                                company = 'N/A'
                                location = 'N/A'
                                
                                if parent:
                                    text_content = parent.get_text()
                                    if 'Nairobi' in text_content:
                                        location = 'Nairobi'
                                    elif 'Mombasa' in text_content:
                                        location = 'Mombasa'
                                    elif 'Kenya' in text_content:
                                        location = 'Kenya'
                                
                                self.jobs.append({
                                    'source': 'BrighterMonday',
                                    'title': title,
                                    'company': company,
                                    'location': location,
                                    'link': href
                                })
                                
                                job_count += 1
                                if job_count >= 20:
                                    break
                                    
                            except Exception as e:
                                continue
                        
                        print(f"Scraped page {page} - Found {job_count} jobs")
                        time.sleep(2)
                        continue
                
                if not job_listings:
                    print(f"No more jobs found on page {page}")
                    break
                
                for job in job_listings:
                    try:
                        # Extract job details
                        title_elem = job.find(['h2', 'h3', 'h4', 'a'])
                        title = title_elem.get_text(strip=True) if title_elem else 'N/A'
                        
                        link_elem = job.find('a', href=True)
                        link = link_elem['href'] if link_elem else 'N/A'
                        if link != 'N/A' and not link.startswith('http'):
                            link = 'https://www.brightermonday.co.ke' + link
                        
                        # Look for company and location
                        all_text = job.get_text()
                        company = 'N/A'
                        location = 'N/A'
                        
                        # Simple extraction
                        if 'Nairobi' in all_text:
                            location = 'Nairobi'
                        elif 'Mombasa' in all_text:
                            location = 'Mombasa'
                        
                        self.jobs.append({
                            'source': 'BrighterMonday',
                            'title': title,
                            'company': company,
                            'location': location,
                            'link': link
                        })
                    except Exception as e:
                        continue
                
                print(f"Scraped page {page} - Found {len(job_listings)} jobs")
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scraping BrighterMonday page {page}: {e}")
                break
    
    def scrape_fuzu(self, max_pages=3):
        """Scrape Fuzu for software engineering jobs"""
        print("Scraping Fuzu...")
        self.setup_driver()
        base_url = "https://www.fuzu.com/ke/jobs/technology"
        
        for page in range(1, max_pages + 1):
            try:
                url = f"{base_url}?page={page}"
                self.driver.get(url)
                
                # Wait for content to load
                time.sleep(3)
                
                soup = BeautifulSoup(self.driver.page_source, 'html.parser')
                
                # Try multiple selectors
                job_listings = (
                    soup.find_all('div', class_=lambda x: x and 'job' in str(x).lower()) or
                    soup.find_all('article')
                )
                
                # Fallback: look for job links
                if not job_listings:
                    links = soup.find_all('a', href=lambda x: x and '/job' in str(x).lower())
                    
                    seen_urls = set()
                    job_count = 0
                    
                    if links:
                        for link in links:
                            try:
                                href = link.get('href', '')
                                if not href or href in seen_urls:
                                    continue
                                
                                # Skip category and navigation pages
                                skip_patterns = ['/jobs/', '/job-seeker', '/discover', '/account']
                                if any(pattern in href for pattern in skip_patterns):
                                    continue
                                
                                title = link.get_text(strip=True)
                                
                                # Filter out non-job titles
                                if not title or len(title) < 10 or len(title) > 150:
                                    continue
                                if any(word in title.lower() for word in ['sign in', 'register', 'browse', 'search']):
                                    continue
                                
                                if not href.startswith('http'):
                                    href = 'https://www.fuzu.com' + href
                                
                                seen_urls.add(href)
                                
                                parent = link.parent
                                company = 'N/A'
                                location = 'N/A'
                                
                                if parent:
                                    text_content = parent.get_text()
                                    if 'Nairobi' in text_content:
                                        location = 'Nairobi'
                                    elif 'Mombasa' in text_content:
                                        location = 'Mombasa'
                                    elif 'Kenya' in text_content:
                                        location = 'Kenya'
                                
                                self.jobs.append({
                                    'source': 'Fuzu',
                                    'title': title,
                                    'company': company,
                                    'location': location,
                                    'link': href
                                })
                                
                                job_count += 1
                                if job_count >= 20:
                                    break
                                    
                            except Exception as e:
                                continue
                        
                        print(f"Scraped page {page} - Found {job_count} jobs")
                        time.sleep(2)
                        continue
                
                if not job_listings:
                    print(f"No more jobs found on page {page}")
                    break
                
                for job in job_listings:
                    try:
                        title_elem = job.find(['h2', 'h3', 'h4', 'a'])
                        title = title_elem.get_text(strip=True) if title_elem else 'N/A'
                        
                        link_elem = job.find('a', href=True)
                        link = link_elem['href'] if link_elem else 'N/A'
                        if link != 'N/A' and not link.startswith('http'):
                            link = 'https://www.fuzu.com' + link
                        
                        all_text = job.get_text()
                        company = 'N/A'
                        location = 'N/A'
                        
                        if 'Nairobi' in all_text:
                            location = 'Nairobi'
                        elif 'Mombasa' in all_text:
                            location = 'Mombasa'
                        
                        self.jobs.append({
                            'source': 'Fuzu',
                            'title': title,
                            'company': company,
                            'location': location,
                            'link': link
                        })
                    except Exception as e:
                        continue
                
                print(f"Scraped page {page} - Found {len(job_listings)} jobs")
                time.sleep(2)
                
            except Exception as e:
                print(f"Error scraping Fuzu page {page}: {e}")
                break
    
    def save_to_csv(self, filename='kenyan_jobs.csv'):
        """Save scraped jobs to CSV file"""
        if not self.jobs:
            print("No jobs to save!")
            return None
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['source', 'title', 'company', 'location', 'link']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            writer.writerows(self.jobs)
        
        print(f"Saved {len(self.jobs)} jobs to {filename}")
        return filename
    
    def send_email(self, csv_file, recipient_email):
        """Send CSV file as email attachment"""
        # Email configuration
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
        
        Total jobs found: {len(self.jobs)}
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
            print("\nPlease set environment variables:")
            print("export SENDER_EMAIL='your_email@gmail.com'")
            print("export EMAIL_PASSWORD='your_app_password'")
            return False


def main():
    scraper = JobScraper()
    
    try:
        # Scrape job boards
        scraper.scrape_brightermonday(max_pages=3)
        scraper.scrape_fuzu(max_pages=3)
        
        # Save to CSV
        csv_file = scraper.save_to_csv('kenyan_jobs.csv')
        
        if csv_file:
            # Send email
            scraper.send_email(csv_file, 'charlesopuba@gmail.com')
    finally:
        # Always close the driver
        scraper.close_driver()


if __name__ == "__main__":
    main()
