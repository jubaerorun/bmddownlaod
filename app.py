from flask import Flask, render_template, jsonify, request, send_file
from flask_cors import CORS
from datetime import datetime, timedelta
import pandas as pd
import json
import os

from config import Config
from database import db, WeatherData, DownloadHistory, ScheduledTask
from data_processor import WeatherDataProcessor
from google_drive_uploader import GoogleDriveUploader
from scheduler import WeatherDataScheduler

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
CORS(app)
db.init_app(app)

# Initialize directories
Config.init_app()

# Initialize scheduler
scheduler = WeatherDataScheduler(app)

# Create database tables
with app.app_context():
    db.create_all()
    print("✅ Database initialized")

# Start scheduler
scheduler.start()

@app.route('/')
def index():
    """Main dashboard"""
    return render_template('index.html', 
                         stations=list(Config.BMD_STATIONS.keys()),
                         config=Config)

@app.route('/download')
def download_page():
    """Download page"""
    return render_template('download.html',
                         stations=list(Config.BMD_STATIONS.keys()),
                         config=Config)

@app.route('/comparison')
def comparison_page():
    """Comparison dashboard"""
    return render_template('comparison.html',
                         stations=list(Config.BMD_STATIONS.keys()),
                         config=Config)

@app.route('/analytics')
def analytics_page():
    """Analytics dashboard"""
    return render_template('analytics.html',
                         stations=list(Config.BMD_STATIONS.keys()),
                         config=Config)

# API Endpoints

@app.route('/api/stations')
def get_stations():
    """Get all stations with details"""
    return jsonify(Config.BMD_STATIONS)

@app.route('/api/download/advanced', methods=['POST'])
def download_advanced():
    """Advanced download with multiple options"""
    try:
        data = request.json
        
        stations = data.get('stations', [])
        start_year = int(data.get('start_year', 2020))
        end_year = int(data.get('end_year', datetime.now().year))
        start_month = int(data.get('start_month', 1))
        end_month = int(data.get('end_month', 12))
        interval = data.get('interval', 'daily')
        file_format = data.get('format', 'excel')
        include_summary = data.get('include_summary', True)
        upload_to_drive = data.get('upload_to_drive', False)
        
        # Validate and process stations
        if not stations or 'all' in stations:
            stations = list(Config.BMD_STATIONS.keys())
        
        # Create date range
        start_date = datetime(start_year, start_month, 1)
        if end_month == 12:
            end_date = datetime(end_year, 12, 31, 23, 59, 59)
        else:
            end_date = datetime(end_year, end_month + 1, 1) - timedelta(seconds=1)
        
        # Generate data
        weather_data = WeatherDataProcessor.generate_historical_data(
            stations, start_date, end_date, interval
        )
        
        df = pd.DataFrame(weather_data)
        
        # Create filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        period = f"{start_year}{start_month:02d}_to_{end_year}{end_month:02d}"
        
        if file_format == 'csv':
            filename = f'bmd_data_{period}_{interval}_{timestamp}.csv'
            filepath = os.path.join(Config.DOWNLOAD_DIR, filename)
            df.to_csv(filepath, index=False)
            mimetype = 'text/csv'
            
        else:  # Excel
            filename = f'bmd_data_{period}_{interval}_{timestamp}.xlsx'
            filepath = os.path.join(Config.DOWNLOAD_DIR, filename)
            
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Raw data
                df.to_excel(writer, sheet_name='Raw Data', index=False)
                
                if include_summary:
                    # Daily summary
                    daily_df = WeatherDataProcessor.aggregate_data(df.copy(), 'daily')
                    daily_df.to_excel(writer, sheet_name='Daily Summary', index=False)
                    
                    # Monthly summary
                    monthly_df = WeatherDataProcessor.aggregate_data(df.copy(), 'monthly')
                    monthly_df.to_excel(writer, sheet_name='Monthly Summary', index=False)
                    
                    # Yearly summary
                    yearly_df = WeatherDataProcessor.aggregate_data(df.copy(), 'yearly')
                    yearly_df.to_excel(writer, sheet_name='Yearly Summary', index=False)
                    
                    # Statistics by station
                    stats_list = []
                    for station in stations:
                        stats = WeatherDataProcessor.calculate_statistics(df, station)
                        stats_row = {
                            'Station': station,
                            'Avg_Temperature': round(stats['temperature']['mean'], 2),
                            'Min_Temperature': round(stats['temperature']['min'], 2),
                            'Max_Temperature': round(stats['temperature']['max'], 2),
                            'Temp_Range': round(stats['temperature']['range'], 2),
                            'Avg_Humidity': round(stats['humidity']['mean'], 2),
                            'Total_Rainfall': round(stats['rainfall']['total'], 2),
                            'Rainy_Days': stats['rainfall']['rainy_days'],
                            'Max_Rainfall': round(stats['rainfall']['max'], 2),
                            'Avg_Pressure': round(stats['pressure']['mean'], 2),
                            'Max_Wind_Speed': round(stats['wind']['max_speed'], 2),
                            'Avg_Wind_Speed': round(stats['wind']['mean_speed'], 2)
                        }
                        stats_list.append(stats_row)
                    
                    stats_df = pd.DataFrame(stats_list)
                    stats_df.to_excel(writer, sheet_name='Station Statistics', index=False)
            
            mimetype = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        
        # Upload to Google Drive if requested
        drive_file_id = None
        if upload_to_drive:
            try:
                uploader = GoogleDriveUploader()
                drive_file_id = uploader.upload_file(filepath)
            except Exception as e:
                print(f"Google Drive upload failed: {str(e)}")
        
        # Save to database
        file_size = os.path.getsize(filepath)
        history = DownloadHistory(
            filename=filename,
            file_type=file_format,
            stations=json.dumps(stations),
            start_date=start_date,
            end_date=end_date,
            interval=interval,
            record_count=len(df),
            file_size=file_size,
            download_type='manual',
            uploaded_to_drive=True if drive_file_id else False,
            drive_file_id=drive_file_id
        )
        db.session.add(history)
        db.session.commit()
        
        return send_file(
            filepath,
            mimetype=mimetype,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/comparison/stations', methods=['POST'])
def compare_stations():
    """Compare multiple stations"""
    try:
        data = request.json
        stations = data.get('stations', [])
        start_date = datetime.fromisoformat(data.get('start_date'))
        end_date = datetime.fromisoformat(data.get('end_date'))
        interval = data.get('interval', 'daily')
        
        # Generate data for each station
        results = {}
        for station in stations:
            weather_data = WeatherDataProcessor.generate_historical_data(
                [station], start_date, end_date, interval
            )
            df = pd.DataFrame(weather_data)
            stats = WeatherDataProcessor.calculate_statistics(df)
            
            results[station] = {
                'stats': stats,
                'record_count': len(df),
                'data_sample': df.head(10).to_dict('records')
            }
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/comparison/periods', methods=['POST'])
def compare_periods():
    """Compare different time periods"""
    try:
        data = request.json
        
        station = data.get('station')
        period1_start = datetime.fromisoformat(data.get('period1_start'))
        period1_end = datetime.fromisoformat(data.get('period1_end'))
        period2_start = datetime.fromisoformat(data.get('period2_start'))
        period2_end = datetime.fromisoformat(data.get('period2_end'))
        interval = data.get('interval', 'daily')
        
        # Get data for period 1
        data1 = WeatherDataProcessor.generate_historical_data(
            [station], period1_start, period1_end, interval
        )
        df1 = pd.DataFrame(data1)
        
        # Get data for period 2
        data2 = WeatherDataProcessor.generate_historical_data(
            [station], period2_start, period2_end, interval
        )
        df2 = pd.DataFrame(data2)
        
        # Compare
        comparison = WeatherDataProcessor.compare_periods(df1, df2)
        
        return jsonify(comparison)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/dashboard/overview', methods=['POST'])
def dashboard_overview():
    """Get dashboard overview data"""
    try:
        data = request.json
        stations = data.get('stations', list(Config.BMD_STATIONS.keys())[:5])
        days = int(data.get('days', 30))
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Generate recent data
        weather_data = WeatherDataProcessor.generate_historical_data(
            stations, start_date, end_date, 'daily'
        )
        
        df = pd.DataFrame(weather_data)
        
        # Prepare chart data
        chart_data = {
            'labels': [],
            'datasets': {
                'temperature': [],
                'humidity': [],
                'rainfall': [],
                'pressure': []
            }
        }
        
        # Get unique dates (last 30 days)
        df['Date'] = pd.to_datetime(df['Timestamp']).dt.date
        dates = sorted(df['Date'].unique())[-30:]
        chart_data['labels'] = [str(d) for d in dates]
        
        # Data for each station
        colors = ['#2563eb', '#7c3aed', '#10b981', '#f59e0b', '#ef4444']
        
        for idx, station in enumerate(stations):
            station_df = df[df['Station'] == station]
            
            # Temperature
            temps = []
            humids = []
            rains = []
            pressures = []
            
            for date in dates:
                day_data = station_df[station_df['Date'] == date]
                temps.append(round(day_data['Temperature_C'].mean(), 1) if len(day_data) > 0 else None)
                humids.append(round(day_data['Humidity_%'].mean(), 1) if len(day_data) > 0 else None)
                rains.append(round(day_data['Rainfall_mm'].sum(), 1) if len(day_data) > 0 else None)
                pressures.append(round(day_data['Pressure_hPa'].mean(), 1) if len(day_data) > 0 else None)
            
            chart_data['datasets']['temperature'].append({
                'label': station,
                'data': temps,
                'borderColor': colors[idx % len(colors)],
                'backgroundColor': colors[idx % len(colors)].replace(')', ', 0.1)').replace('rgb', 'rgba'),
                'tension': 0.4
            })
            
            chart_data['datasets']['humidity'].append({
                'label': station,
                'data': humids,
                'borderColor': colors[idx % len(colors)],
                'backgroundColor': colors[idx % len(colors)].replace(')', ', 0.1)').replace('rgb', 'rgba'),
                'tension': 0.4
            })
            
            chart_data['datasets']['rainfall'].append({
                'label': station,
                'data': rains,
                'backgroundColor': colors[idx % len(colors)].replace(')', ', 0.6)').replace('rgb', 'rgba'),
            })
            
            chart_data['datasets']['pressure'].append({
                'label': station,
                'data': pressures,
                'borderColor': colors[idx % len(colors)],
                'backgroundColor': colors[idx % len(colors)].replace(')', ', 0.1)').replace('rgb', 'rgba'),
                'tension': 0.4
            })
        
        # Overall statistics
        overall_stats = WeatherDataProcessor.calculate_statistics(df)
        
        response = {
            'chart_data': chart_data,
            'statistics': overall_stats,
            'total_records': len(df),
            'stations_count': len(stations),
            'date_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
        }
        
        return jsonify(response)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/history/downloads')
def download_history():
    """Get download history"""
    try:
        limit = request.args.get('limit', 50, type=int)
        downloads = DownloadHistory.query.order_by(
            DownloadHistory.created_at.desc()
        ).limit(limit).all()
        
        return jsonify([d.to_dict() for d in downloads])
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/scheduler/status')
def scheduler_status():
    """Get scheduler status"""
    try:
        jobs = []
        for job in scheduler.scheduler.get_jobs():
            jobs.append({
                'id': job.id,
                'name': job.name,
                'next_run': job.next_run_time.isoformat() if job.next_run_time else None
            })
        
        return jsonify({
            'running': scheduler.scheduler.running,
            'jobs': jobs
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*80)
    print("BMD ADVANCED WEATHER DATA MANAGEMENT SYSTEM")
    print("="*80)
    print("\n📊 Dashboard: http://localhost:5000")
    print("📥 Download: http://localhost:5000/download")
    print("📈 Comparison: http://localhost:5000/comparison")
    print("📉 Analytics: http://localhost:5000/analytics")
    print("\n⏰ Auto-Download: Sunday 10:00 AM (Every Week)")
    print("☁️  Google Drive: Configured\n")
    print("="*80 + "\n")
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
    except KeyboardInterrupt:
        scheduler.stop()
        print("\n\nServer stopped gracefully\n")