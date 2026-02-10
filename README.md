# SEB Youth LAB Internship – ECB Exchange Rates ETL Homework

Simple ETL pipeline that fetches and processes Euro reference exchange rates from the ECB.

### What it does
- Downloads daily (`eurofxref.zip`) and historical (`eurofxref-hist.zip`) data
- Extracts rates only for **USD**, **SEK**, **GBP**, **JPY**
- Retrieves the latest daily rate
- Calculates historical mean (over all available data)
- Saves result as a styled HTML table (`exchange_rates.html`)

# AI Assistance 

ChatGPT 5.2 was used occasionally for general guidance, clarification of requirements and ETL design ideas.

All implementation, code, and final solution were written, tested, and reviewed independently by me.


### Requirements
- Python 3.10+
- pandas
- requests

### Installation & Setup
```bash
# Create and activate virtual environment (recommended)
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
