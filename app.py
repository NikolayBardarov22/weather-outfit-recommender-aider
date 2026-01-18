import os
import requests
import openai
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

app = Flask(__name__)
load_dotenv()

def get_weather(city_name):
    api_key = os.getenv('OPENWEATHER_API_KEY')
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {'q': city_name, 'appid': api_key, 'units': 'metric'}
    response = requests.get(base_url, params=params)
    return response.json()

def get_outfit_suggestion(weather_data):
    try:
        openai.api_key = os.getenv('OPENAI_API_KEY')
        client = openai.OpenAI()
        
        # Create a more detailed prompt for better outfit suggestions
        weather_desc = f"Temperature: {weather_data['main']['temp']}°C, "
        weather_desc += f"Humidity: {weather_data['main']['humidity']}%, "
        weather_desc += f"Weather: {weather_data['weather'][0]['description']}"
        
        prompt = f"Given the current weather conditions: {weather_desc}, suggest a suitable outfit. Keep it concise and practical."
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Unable to get outfit suggestion: {str(e)}"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_weather', methods=['POST'])
def weather():
    try:
        data = request.get_json()
        city_name = data.get('city', '').strip()
        
        if not city_name:
            return jsonify({'error': 'Please enter a city name'}), 400
        
        weather_data = get_weather(city_name)
        
        if weather_data.get('cod') != 200:
            return jsonify({'error': 'City not found or API error'}), 400
        
        # Get outfit suggestion
        outfit_suggestion = get_outfit_suggestion(weather_data)
        
        # Format weather data for display
        weather_info = {
            'city': city_name,
            'temperature': f"{weather_data['main']['temp']}°C",
            'feels_like': f"{weather_data['main']['feels_like']}°C",
            'humidity': f"{weather_data['main']['humidity']}%",
            'description': weather_data['weather'][0]['description'].title(),
            'wind_speed': f"{weather_data['wind']['speed']} m/s",
            'outfit_suggestion': outfit_suggestion
        }
        
        return jsonify(weather_info)
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)
