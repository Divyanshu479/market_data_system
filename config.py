"""
Configuration file for Market Data Automation System
"""

import os
from datetime import datetime

# API Configuration
API_KEYS = {
    'alpha_vantage': os.getenv('ALPHA_VANTAGE_KEY', 'demo'),
    'finnhub': os.getenv('FINNHUB_KEY', 'demo'),
}

# Data Configuration
SYMBOLS = ['AAPL', 'GOOGL', 'MSFT', 'AMZN', 'TSLA']
DATA_REFRESH_INTERVAL = 300  # seconds (5 minutes)

# File Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
REPORTS_DIR = os.path.join(BASE_DIR, 'reports')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# Create directories if they don't exist
for directory in [DATA_DIR, REPORTS_DIR, LOGS_DIR]:
    os.makedirs(directory, exist_ok=True)

# Report Configuration
REPORT_FREQUENCY = 'daily'  # daily, weekly, monthly
REPORT_FORMAT = ['pdf', 'html', 'excel']

# Email Configuration (optional)
EMAIL_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': os.getenv('SENDER_EMAIL', ''),
    'sender_password': os.getenv('EMAIL_PASSWORD', ''),
    'recipients': ['recipient@example.com']
}

# Logging Configuration
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

# Database Configuration (SQLite)
DATABASE_PATH = os.path.join(DATA_DIR, 'market_data.db')

# Visualization Settings
CHART_STYLE = 'seaborn'
FIGURE_SIZE = (12, 6)
DPI = 100
