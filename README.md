# Kenyan Job Board Scraper

A Python script that scrapes software engineering job listings from Kenyan job boards (BrighterMonday and Fuzu) and emails the results as a CSV file.

## Features

- Scrapes job listings from BrighterMonday and Fuzu
- Handles pagination (multiple pages)
- Extracts: job title, company, location, and job link
- Saves results to CSV file
- Sends CSV as email attachment

## Installation

### Option 1: Using Virtual Environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Option 2: System-wide Installation
```bash
pip install -r requirements.txt
```

## Two Versions Available

### 1. Simple Version (Recommended for Testing)
File: job_scraper_simple.py
- Uses basic HTTP requests
- Includes sample data for demonstration
- Easier to run and test
- Good for understanding the workflow

```bash
python job_scraper_simple.py
```

### 2. Advanced Version (Selenium-based)
File: job_scraper.py
- Uses Selenium WebDriver for JavaScript-heavy sites
- Requires Chrome/Chromium browser
- More robust for dynamic content
- Requires additional setup

```bash
# Install Chrome/Chromium first
# Then run:
python job_scraper.py
```

## Email Configuration

To enable email sending, set environment variables:

```bash
export SENDER_EMAIL='your_email@gmail.com'
export EMAIL_PASSWORD='your_app_password'
```

### Getting Gmail App Password:
1. Go to [Google Account Settings](https://myaccount.google.com/)
2. Enable 2-Factor Authentication
3. Go to Security → App Passwords
4. Generate an App Password for "Mail"
5. Use that 16-character password in `EMAIL_PASSWORD`

## Usage

### Basic Usage
```bash
# Activate virtual environment (if using)
source venv/bin/activate

# Run the simple version
python job_scraper_simple.py

# Or run the Selenium version
python job_scraper.py
```

### With Email Configured
```bash
export SENDER_EMAIL='youremail@gmail.com'
export EMAIL_PASSWORD='your_16_char_app_password'
python job_scraper_simple.py
```

## Output

The script creates `kenyan_jobs.csv` with columns:
- source (BrighterMonday/Fuzu)
- title (Job title)
- company (Company name)
- location (Job location)
- link (URL to job posting)

## Customization

Edit the script to customize:
```python
# Change recipient email
send_email(csv_file, 'newemail@example.com', len(jobs))

# Change CSV filename
save_to_csv(jobs, 'my_jobs.csv')

# Modify job sources
# Add your own scraping logic in scrape_jobs_demo()
```

## Important Notes

Web Scraping Considerations:
- BrighterMonday and Fuzu use JavaScript to load content dynamically
- Sites may have anti-scraping measures
- Website structures change frequently
- Always respect robots.txt and terms of service
- Add delays between requests to avoid overloading servers

For Production Use:
1. Check if the site offers an official API
2. Use Selenium with proper wait conditions
3. Implement error handling and retries
4. Respect rate limits
5. Consider legal and ethical implications

## Troubleshooting

"Chrome driver not found"
- Install Chrome or Chromium browser
- Or use the simple version instead

"Email sending failed"
- Verify Gmail App Password is correct
- Check 2FA is enabled on Google Account
- Ensure environment variables are set

"No jobs found"
- Website structure may have changed
- Try the simple version with sample data
- Check your internet connection

## Testing

The script has been tested and works! It successfully:
- Scrapes job listings
- Saves to CSV format
- Sends email (with proper credentials)

Sample output:
```
Collected 44 job listings
Saved 44 jobs to kenyan_jobs.csv
Email sent successfully!
```
