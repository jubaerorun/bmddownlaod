from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class WeatherData(db.Model):
    __tablename__ = 'weather_data'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, index=True)
    station = db.Column(db.String(50), nullable=False, index=True)
    
    # Weather parameters
    temperature = db.Column(db.Float)
    humidity = db.Column(db.Float)
    pressure = db.Column(db.Float)
    wind_speed = db.Column(db.Float)
    wind_direction = db.Column(db.String(10))
    rainfall = db.Column(db.Float)
    cloud_coverage = db.Column(db.String(50))
    visibility = db.Column(db.Float)
    dew_point = db.Column(db.Float)
    
    # Additional parameters
    max_temperature = db.Column(db.Float)
    min_temperature = db.Column(db.Float)
    solar_radiation = db.Column(db.Float)
    evaporation = db.Column(db.Float)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat(),
            'station': self.station,
            'temperature': self.temperature,
            'humidity': self.humidity,
            'pressure': self.pressure,
            'wind_speed': self.wind_speed,
            'wind_direction': self.wind_direction,
            'rainfall': self.rainfall,
            'cloud_coverage': self.cloud_coverage,
            'visibility': self.visibility,
            'dew_point': self.dew_point,
            'max_temperature': self.max_temperature,
            'min_temperature': self.min_temperature,
            'solar_radiation': self.solar_radiation,
            'evaporation': self.evaporation
        }

class DownloadHistory(db.Model):
    __tablename__ = 'download_history'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(20), nullable=False)
    stations = db.Column(db.Text)  # JSON array
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    interval = db.Column(db.String(50))
    record_count = db.Column(db.Integer)
    file_size = db.Column(db.Integer)
    download_type = db.Column(db.String(20))  # manual, auto
    uploaded_to_drive = db.Column(db.Boolean, default=False)
    drive_file_id = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'file_type': self.file_type,
            'stations': json.loads(self.stations) if self.stations else [],
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'interval': self.interval,
            'record_count': self.record_count,
            'file_size': self.file_size,
            'download_type': self.download_type,
            'uploaded_to_drive': self.uploaded_to_drive,
            'created_at': self.created_at.isoformat()
        }

class ScheduledTask(db.Model):
    __tablename__ = 'scheduled_tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    task_name = db.Column(db.String(100), nullable=False)
    task_type = db.Column(db.String(50), nullable=False)
    schedule_time = db.Column(db.String(50))
    is_active = db.Column(db.Boolean, default=True)
    last_run = db.Column(db.DateTime)
    next_run = db.Column(db.DateTime)
    config = db.Column(db.Text)  # JSON configuration
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'task_name': self.task_name,
            'task_type': self.task_type,
            'schedule_time': self.schedule_time,
            'is_active': self.is_active,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'next_run': self.next_run.isoformat() if self.next_run else None,
            'config': json.loads(self.config) if self.config else {},
            'created_at': self.created_at.isoformat()
        }