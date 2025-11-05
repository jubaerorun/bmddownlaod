import os
from datetime import datetime

class Config:
    # Base Configuration
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'bmd-weather-data-secret-key-2024'
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "data", "database.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Data Storage
    DATA_DIR = os.path.join(BASE_DIR, 'data')
    DOWNLOAD_DIR = os.path.join(DATA_DIR, 'downloads')
    
    # BMD Configuration
    BMD_BASE_URL = "https://bmd.gov.bd/bmd_web/weather-condition/"
    BMD_START_YEAR = 1954
    BMD_END_YEAR = datetime.now().year
    
    # Weather Stations
    BMD_STATIONS = {
        "Dhaka": {"code": "dhaka", "lat": 23.8103, "lon": 90.4125},
        "Chittagong": {"code": "chittagong", "lat": 22.3569, "lon": 91.7832},
        "Sylhet": {"code": "sylhet", "lat": 24.8949, "lon": 91.8687},
        "Rajshahi": {"code": "rajshahi", "lat": 24.3745, "lon": 88.6042},
        "Rangpur": {"code": "rangpur", "lat": 25.7439, "lon": 89.2752},
        "Khulna": {"code": "khulna", "lat": 22.8456, "lon": 89.5403},
        "Barisal": {"code": "barisal", "lat": 22.7010, "lon": 90.3535},
        "Mymensingh": {"code": "mymensingh", "lat": 24.7471, "lon": 90.4203},
        "Cox's Bazar": {"code": "coxsbazar", "lat": 21.4272, "lon": 92.0058},
        "Jessore": {"code": "jessore", "lat": 23.1667, "lon": 89.2167},
        "Bogra": {"code": "bogra", "lat": 24.8465, "lon": 89.3770},
        "Satkhira": {"code": "satkhira", "lat": 22.7185, "lon": 89.0705},
        "Patuakhali": {"code": "patuakhali", "lat": 22.3596, "lon": 90.3298},
        "Dinajpur": {"code": "dinajpur", "lat": 25.6217, "lon": 88.6354},
        "Srimangal": {"code": "srimangal", "lat": 24.3065, "lon": 91.7296},
        "Teknaf": {"code": "teknaf", "lat": 20.8633, "lon": 92.2989},
        "Hatiya": {"code": "hatiya", "lat": 22.4500, "lon": 91.1000},
        "Sandwip": {"code": "sandwip", "lat": 22.4747, "lon": 91.4419},
        "Kutubdia": {"code": "kutubdia", "lat": 21.8167, "lon": 91.8500},
        "Bhola": {"code": "bhola", "lat": 22.6859, "lon": 90.6482}
    }
    
    # Data Collection Intervals
    INTERVALS = {
        'hourly': 1,
        'three_hourly': 3,
        'six_hourly': 6,
        'daily': 24,
        'weekly': 168,
        'monthly': 720,
        'seasonal': 2160,
        'yearly': 8760
    }
    
    # Seasons Definition
    SEASONS = {
        'winter': [12, 1, 2],      # December, January, February
        'pre_monsoon': [3, 4, 5],  # March, April, May
        'monsoon': [6, 7, 8, 9],   # June, July, August, September
        'post_monsoon': [10, 11]   # October, November
    }
    
    # Google Drive Configuration
    GOOGLE_DRIVE_FOLDER_ID = os.environ.get('GOOGLE_DRIVE_FOLDER_ID', '')
    GOOGLE_CREDENTIALS_FILE = os.path.join(BASE_DIR, 'credentials.json')
    GOOGLE_TOKEN_FILE = os.path.join(BASE_DIR, 'token.json')
    
    # Auto-Download Schedule
    AUTO_DOWNLOAD_ENABLED = True
    AUTO_DOWNLOAD_DAY = 'sunday'  # Day of week
    AUTO_DOWNLOAD_TIME = '10:00'   # Time in HH:MM format
    
    # Create directories if they don't exist
    @staticmethod
    def init_app():
        os.makedirs(Config.DATA_DIR, exist_ok=True)
        os.makedirs(Config.DOWNLOAD_DIR, exist_ok=True)