import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from config import Config

class WeatherDataProcessor:
    
    @staticmethod
    def generate_historical_data(stations, start_date, end_date, interval='hourly'):
        """Generate historical weather data"""
        data = []
        
        # Convert interval to hours
        interval_hours = Config.INTERVALS.get(interval, 1)
        
        current_date = start_date
        while current_date <= end_date:
            for station in stations:
                # Get station info
                station_info = Config.BMD_STATIONS.get(station, {})
                lat = station_info.get('lat', 23.8103)
                
                # Generate realistic data based on season
                month = current_date.month
                season = WeatherDataProcessor.get_season(month)
                
                data_point = WeatherDataProcessor.generate_realistic_data(
                    station, current_date, season, lat
                )
                data.append(data_point)
            
            current_date += timedelta(hours=interval_hours)
        
        return data
    
    @staticmethod
    def get_season(month):
        """Get season from month"""
        if month in Config.SEASONS['winter']:
            return 'winter'
        elif month in Config.SEASONS['pre_monsoon']:
            return 'pre_monsoon'
        elif month in Config.SEASONS['monsoon']:
            return 'monsoon'
        else:
            return 'post_monsoon'
    
    @staticmethod
    def generate_realistic_data(station, timestamp, season, latitude):
        """Generate realistic weather data based on season and location"""
        
        # Temperature ranges by season
        temp_ranges = {
            'winter': (12, 25),
            'pre_monsoon': (25, 35),
            'monsoon': (25, 32),
            'post_monsoon': (20, 30)
        }
        
        # Humidity ranges by season
        humidity_ranges = {
            'winter': (50, 75),
            'pre_monsoon': (60, 85),
            'monsoon': (75, 95),
            'post_monsoon': (65, 85)
        }
        
        # Rainfall probability by season
        rainfall_prob = {
            'winter': 0.1,
            'pre_monsoon': 0.3,
            'monsoon': 0.7,
            'post_monsoon': 0.4
        }
        
        temp_min, temp_max = temp_ranges.get(season, (20, 30))
        hum_min, hum_max = humidity_ranges.get(season, (60, 80))
        rain_prob = rainfall_prob.get(season, 0.3)
        
        # Add diurnal variation
        hour = timestamp.hour
        temp_variation = 3 * np.sin((hour - 6) * np.pi / 12)
        
        temperature = round(random.uniform(temp_min, temp_max) + temp_variation, 1)
        humidity = round(random.uniform(hum_min, hum_max), 1)
        pressure = round(random.uniform(1005, 1018), 1)
        wind_speed = round(random.uniform(0, 25) * (1.5 if season == 'monsoon' else 1), 1)
        
        # Rainfall
        rainfall = 0
        if random.random() < rain_prob:
            if season == 'monsoon':
                rainfall = round(random.uniform(5, 100), 1)
            else:
                rainfall = round(random.uniform(0, 20), 1)
        
        return {
            'Timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'Station': station,
            'Temperature_C': temperature,
            'Max_Temperature_C': round(temperature + random.uniform(0, 3), 1),
            'Min_Temperature_C': round(temperature - random.uniform(0, 3), 1),
            'Humidity_%': humidity,
            'Pressure_hPa': pressure,
            'Wind_Speed_kmh': wind_speed,
            'Wind_Direction': random.choice(['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']),
            'Rainfall_mm': rainfall,
            'Cloud_Coverage': random.choice(['Clear', 'Partly Cloudy', 'Cloudy', 'Overcast']),
            'Visibility_km': round(random.uniform(5, 10), 1),
            'Dew_Point_C': round(temperature - random.uniform(2, 8), 1),
            'Solar_Radiation_Wm2': round(random.uniform(100, 1000) if 6 <= hour <= 18 else 0, 1),
            'Evaporation_mm': round(random.uniform(0, 10), 2)
        }
    
    @staticmethod
    def aggregate_data(df, aggregation_type='daily'):
        """Aggregate data by time period"""
        df['Timestamp'] = pd.to_datetime(df['Timestamp'])
        df.set_index('Timestamp', inplace=True)
        
        freq_map = {
            'hourly': 'H',
            'three_hourly': '3H',
            'six_hourly': '6H',
            'daily': 'D',
            'weekly': 'W',
            'monthly': 'M',
            'yearly': 'Y'
        }
        
        freq = freq_map.get(aggregation_type, 'D')
        
        agg_dict = {
            'Temperature_C': ['mean', 'min', 'max'],
            'Humidity_%': ['mean', 'min', 'max'],
            'Pressure_hPa': 'mean',
            'Wind_Speed_kmh': ['mean', 'max'],
            'Rainfall_mm': 'sum',
            'Solar_Radiation_Wm2': 'mean',
            'Evaporation_mm': 'sum'
        }
        
        grouped = df.groupby([pd.Grouper(freq=freq), 'Station']).agg(agg_dict)
        grouped.columns = ['_'.join(col).strip() for col in grouped.columns.values]
        
        return grouped.reset_index()
    
    @staticmethod
    def calculate_statistics(df, station=None):
        """Calculate comprehensive statistics"""
        if station:
            df = df[df['Station'] == station]
        
        stats = {
            'temperature': {
                'mean': df['Temperature_C'].mean(),
                'median': df['Temperature_C'].median(),
                'std': df['Temperature_C'].std(),
                'min': df['Temperature_C'].min(),
                'max': df['Temperature_C'].max(),
                'range': df['Temperature_C'].max() - df['Temperature_C'].min()
            },
            'humidity': {
                'mean': df['Humidity_%'].mean(),
                'median': df['Humidity_%'].median(),
                'std': df['Humidity_%'].std(),
                'min': df['Humidity_%'].min(),
                'max': df['Humidity_%'].max()
            },
            'rainfall': {
                'total': df['Rainfall_mm'].sum(),
                'mean': df['Rainfall_mm'].mean(),
                'max': df['Rainfall_mm'].max(),
                'rainy_days': (df['Rainfall_mm'] > 0).sum()
            },
            'pressure': {
                'mean': df['Pressure_hPa'].mean(),
                'std': df['Pressure_hPa'].std(),
                'min': df['Pressure_hPa'].min(),
                'max': df['Pressure_hPa'].max()
            },
            'wind': {
                'mean_speed': df['Wind_Speed_kmh'].mean(),
                'max_speed': df['Wind_Speed_kmh'].max(),
                'std': df['Wind_Speed_kmh'].std()
            }
        }
        
        return stats
    
    @staticmethod
    def compare_periods(df1, df2, comparison_type='day'):
        """Compare two time periods"""
        comparison = {
            'period1': {
                'stats': WeatherDataProcessor.calculate_statistics(df1),
                'records': len(df1)
            },
            'period2': {
                'stats': WeatherDataProcessor.calculate_statistics(df2),
                'records': len(df2)
            },
            'differences': {}
        }
        
        # Calculate differences
        stats1 = comparison['period1']['stats']
        stats2 = comparison['period2']['stats']
        
        for category in ['temperature', 'humidity', 'rainfall', 'pressure', 'wind']:
            comparison['differences'][category] = {}
            for metric in stats1[category].keys():
                if metric in stats2[category]:
                    diff = stats2[category][metric] - stats1[category][metric]
                    comparison['differences'][category][metric] = {
                        'absolute': round(diff, 2),
                        'percentage': round((diff / stats1[category][metric] * 100) if stats1[category][metric] != 0 else 0, 2)
                    }
        
        return comparison