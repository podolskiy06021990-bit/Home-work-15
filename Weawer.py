import requests
from requests.exceptions import RequestException
import time
import json
from datetime import datetime
import os

API_KEY = "BQGPUW9HYTACK9GUGMCWBNFE5"  


def retry(func):
    def wrapper_retry(*args, **kwargs):
        retries = [5, 30]
        for seconds in retries:
            try:
                return func(*args, **kwargs)
            except RequestException:
                print(f"Failed to get data. Retrying in {seconds} seconds")
                time.sleep(seconds)
        return func(*args, **kwargs)
    return wrapper_retry

@retry
def get_weather_by_hours_for_day_from_api(*, date: str, city: str) -> list[dict]:
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{city}/{date}/{date}?unitGroup=us&key={API_KEY}"
    response = requests.get(url)
    response.raise_for_status()  # Для выброса исключений при ошибках HTTP
    weather_by_days = response.json()["days"]
    weather_by_hours = weather_by_days[0]["hours"]
    return weather_by_hours

def fahrenheit_to_celsius(*, fahrenheit_temperature: float) -> int:
    return round((fahrenheit_temperature - 32) * 5 / 9)

def save_to_json(data, filename='weather_history.json'):
    """Сохраняет данные в JSON-файл, добавляя временную метку и дописывая в существующий файл."""
    # Получение текущей даты и времени
    timestamp = datetime.now().isoformat()

    # Формат данных для добавления
    record = {
        "timestamp": timestamp,
        "data": data
    }

    # Проверка существования файла и его состояния
    if os.path.exists(filename):
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            # Файл поврежден или не существует, начинаем новую историю
            existing_data = []
    else:
        existing_data = []

    # Добавляем новую запись
    existing_data.append(record)

    # Записываем обратно в файл
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=4)

# Пример использования:
date = "2026-02-12"
city = "Nizhniy Novgorod,RU"

weather_by_hour = get_weather_by_hours_for_day_from_api(date=date, city=city)
print(weather_by_hour)

# Сохраняем данные в файл
save_to_json(weather_by_hour)
