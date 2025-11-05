from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime, timedelta
import pandas as pd
import os
from config import Config
from data_processor import WeatherDataProcessor
from google_drive_uploader import GoogleDriveUploader
from database import db, DownloadHistory
import json

class WeatherDataScheduler:
    
    def __init__(self, app=None):
        self.scheduler = BackgroundScheduler()
        self.app = app
        self.uploader = GoogleDriveUploader()
    
    def start(self):
        """Start the scheduler"""
        # Add weekly auto-download job
        self.scheduler.add_job(
            func=self.auto_download_weekly,
            trigger=CronTrigger(
                day_of_week='sun',  # Sunday
                hour=10,
                minute=0
            ),
            id='weekly_auto_download',
            name='Weekly Auto Download to Google Drive',
            replace_existing=True
        )
        
        self.scheduler.start()
        print("✅ Scheduler started - Weekly auto-download configured for Sunday 10:00 AM")
    
    def stop(self):
        """Stop the scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            print("Scheduler stopped")
    
    def auto_download_weekly(self):
        """Auto download data and upload to Google Drive"""
        print(f"\n{'='*60}")
        print(f"Auto-Download Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}\n")
        
        try:
            with self.app.app_context():
                # Get all stations
                stations = list(Config.BMD_STATIONS.keys())
                
                # Calculate date range (last 7 days)
                end_date = datetime.now()
                start_date = end_date - timedelta(days=7)
                
                # Generate data
                print("Generating weather data...")
                data = WeatherDataProcessor.generate_historical_data(
                    stations, start_date, end_date, interval='hourly'
                )
                
                df = pd.DataFrame(data)
                
                # Create filename
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'bmd_auto_download_{timestamp}.xlsx'
                filepath = os.path.join(Config.DOWNLOAD_DIR, filename)
                
                # Save to Excel
                print(f"Saving to {filename}...")
                with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                    # Main data
                    df.to_excel(writer, sheet_name='Raw Data', index=False)
                    
                    # Daily aggregation
                    daily_df = WeatherDataProcessor.aggregate_data(df.copy(), 'daily')
                    daily_df.to_excel(writer, sheet_name='Daily Summary', index=False)
                    
                    # Statistics by station
                    stats_data = []
                    for station in stations:
                        stats = WeatherDataProcessor.calculate_statistics(df, station)
                        stats_row = {
                            'Station': station,
                            'Avg_Temp': round(stats['temperature']['mean'], 2),
                            'Min_Temp': round(stats['temperature']['min'], 2),
                            'Max_Temp': round(stats['temperature']['max'], 2),
                            'Avg_Humidity': round(stats['humidity']['mean'], 2),
                            'Total_Rainfall': round(stats['rainfall']['total'], 2),
                            'Max_Wind_Speed': round(stats['wind']['max_speed'], 2)
                        }
                        stats_data.append(stats_row)
                    
                    stats_df = pd.DataFrame(stats_data)
                    stats_df.to_excel(writer, sheet_name='Statistics', index=False)
                
                # Upload to Google Drive
                print("Uploading to Google Drive...")
                file_id = self.uploader.upload_file(filepath)
                
                # Save to database
                history = DownloadHistory(
                    filename=filename,
                    file_type='excel',
                    stations=json.dumps(stations),
                    start_date=start_date,
                    end_date=end_date,
                    interval='hourly',
                    record_count=len(df),
                    file_size=os.path.getsize(filepath),
                    download_type='auto',
                    uploaded_to_drive=True if file_id else False,
                    drive_file_id=file_id
                )
                db.session.add(history)
                db.session.commit()
                
                print(f"\n{'='*60}")
                print(f"✅ Auto-Download Completed Successfully!")
                print(f"   - Records: {len(df):,}")
                print(f"   - File: {filename}")
                print(f"   - Google Drive: {'✅ Uploaded' if file_id else '❌ Failed'}")
                print(f"{'='*60}\n")
                
        except Exception as e:
            print(f"\n❌ Auto-Download Failed: {str(e)}\n")