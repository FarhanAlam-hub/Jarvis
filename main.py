import speech_recognition as sr
import webbrowser
import pyttsx3
import musiclibrary
import os
from openai import OpenAI
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import psutil #system monitoring library
import pyautogui #Screenshots
import time
import requests # Weather API request

# Register Brave browser
brave_path = r"C:\Users\farha\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe"
webbrowser.register('brave', None, webbrowser.BackgroundBrowser(brave_path))

recognizer = sr.Recognizer()

def speak(text):
    engine = pyttsx3.init()  # init once, globally
    engine.setProperty('rate', 135)      # speech speed (default ~200)
    engine.setProperty('volume', 1.0)    # 0.0 to 1.0
    engine.say(text)
    engine.runAndWait()

def stop_speaking():
    pass

def aiProcess(command):
    client = OpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
    )

    completion = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "system", "content": "You are a virtual assistant named Jarvis, skilled in general tasks like Alexa and Google Assistant in brief."},
        {"role": "user", "content": command}
    ]
    )
    return completion.choices[0].message.content

def listenCommand():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("Listening...")
        audio = recognizer.listen(
            source,
            timeout=None,
            phrase_time_limit=7
        )

    command = recognizer.recognize_google(audio)
    return command

def waitForWakeWord():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)

        print("Waiting for wake word...")

        while True:
            try:
                audio = recognizer.listen(
                        source,
                        timeout=5,
                        phrase_time_limit=3
                    )

                print("Wake word audio captured!")
                text = recognizer.recognize_google(audio).lower()

                print("Heard:", text)

                if "hey jarvis" in text or text.strip() == "jarvis":
                    print("Wake word detected!")
                    speak("Yes, how can I help you?")
                    return

            except sr.UnknownValueError:
                continue

            except sr.WaitTimeoutError:
                continue

            except sr.RequestError:
                print("Speech recognition service unavailable.")

def set_volume(level):
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    volume.SetMasterVolumeLevelScalar(level / 100, None)

def change_volume(amount):
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    current = volume.GetMasterVolumeLevelScalar() * 100
    new_volume = max(0, min(100, current + amount))

    volume.SetMasterVolumeLevelScalar(new_volume / 100, None)

    return int(new_volume)


def mute_volume():
    devices = AudioUtilities.GetSpeakers()
    volume = devices.EndpointVolume

    current_mute = volume.GetMute()
    volume.SetMute(not current_mute, None)

    return not current_mute

def get_battery_status():
    battery = psutil.sensors_battery()

    if battery is None:
        return "Battery information is not available."

    percentage = battery.percent
    charging = battery.power_plugged

    if charging:
        return f"Battery is {percentage}% and currently charging."
    else:
        return f"Battery is {percentage}% and not charging."

def get_system_status():
    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent

    return cpu, ram

def take_screenshot():
    folder = os.path.join(os.path.expanduser("~"), "Pictures", "Jarvis_Screenshots")
    os.makedirs(folder, exist_ok=True)

    filename = f"screenshot_{int(time.time())}.png"
    filepath = os.path.join(folder, filename)

    screenshot = pyautogui.screenshot()
    screenshot.save(filepath)

    return f"Screenshot saved successfully at {filepath}"

def get_weather(city):
    try:
        # Get city coordinates
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"

        geo_response = requests.get(
            geo_url,
            params={
                "name": city,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=10
        )

        geo_data = geo_response.json()

        if not geo_data.get("results"):
            return f"Sorry, I couldn't find the city {city}."

        location = geo_data["results"][0]

        latitude = location["latitude"]
        longitude = location["longitude"]
        city_name = location["name"]
        country = location.get("country", "")

        # Get current weather
        weather_url = "https://api.open-meteo.com/v1/forecast"

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
                "timezone": "auto"
            },
            timeout=10
        )

        weather_data = weather_response.json()
        current = weather_data["current"]

        temperature = current["temperature_2m"]
        feels_like = current["apparent_temperature"]
        humidity = current["relative_humidity_2m"]
        wind = current["wind_speed_10m"]
        code = current["weather_code"]

        conditions = {
            0: "Clear sky",
            1: "Mainly clear",
            2: "Partly cloudy",
            3: "Overcast",
            45: "Foggy",
            48: "Foggy",
            51: "Light drizzle",
            53: "Moderate drizzle",
            55: "Heavy drizzle",
            61: "Light rain",
            63: "Moderate rain",
            65: "Heavy rain",
            71: "Light snowfall",
            73: "Moderate snowfall",
            75: "Heavy snowfall",
            80: "Rain showers",
            81: "Moderate rain showers",
            82: "Heavy rain showers",
            95: "Thunderstorm"
        }

        condition = conditions.get(code, "Unknown conditions")

        return (
            f"Current weather in {city_name}, {country}: "
            f"{condition}. Temperature: {temperature}°C, "
            f"feels like {feels_like}°C, "
            f"humidity {humidity}%, "
            f"wind speed {wind} km/h."
        )

    except Exception as e:
        return f"Unable to fetch weather information: {e}"

def processCommand(c, voice=True):
    c = c.lower()
    print(f"Processing command: {c}")

    response = ""

    if "open google" in c:
        response = "Opening Google"
        webbrowser.get('brave').open("https://google.com")

    elif "open youtube" in c:
        response = "Opening YouTube"
        webbrowser.get('brave').open("https://youtube.com")

    elif "open chess" in c:
        response = "Opening Chess"
        webbrowser.get('brave').open("https://www.chess.com/home")

    elif "open erp" in c:
        response = "Opening your ERP"
        webbrowser.open("http://globalinstitutes.in/")

    elif "open github" in c:
        response = "Opening GitHub"
        webbrowser.get('brave').open("https://github.com/")

    elif "open linkedin" in c:
        response = "Opening LinkedIn"
        webbrowser.open("https://www.linkedin.com/in/farhanalam0605")

    elif c.startswith("play"):
        song = c.split(" ")[1]
        response = f"Playing {song}"
        link = musiclibrary.music[song]
        webbrowser.get('brave').open(link)

    elif "increase volume" in c:
        level = change_volume(10)
        response = f"Volume increased to {level}%"
    
    elif "decrease volume" in c:
        level = change_volume(-10)
        response = f"Volume decreased to {level}%"
    
    elif "unmute" in c:
        mute_volume()
        response = "Volume unmuted"
    
    elif "mute" in c:
        mute_volume()
        response = "Volume muted"

    elif "volume" in c:
            try:
                level = int(''.join(filter(str.isdigit, c)))
                level = max(0, min(level, 100))

                set_volume(level)
                response = f"Volume set to {level}%"

            except ValueError:
                response = "Please specify a volume between 0 and 100."
    
    elif "battery" in c:
        response = get_battery_status()

    elif "system status" in c:
        cpu, ram = get_system_status()
        response = f"CPU usage is {cpu}% and RAM usage is {ram}%."

    elif "cpu" in c:
        cpu, ram = get_system_status()
        response = f"CPU usage is {cpu}%."

    elif "ram" in c:
        cpu, ram = get_system_status()
        response = f"RAM usage is {ram}%."

    elif "screenshot" in c or "take a picture" in c:
        take_screenshot()
        response = "Screenshot captured successfully."

    elif any(word in c for word in ["weather", "temperature", "raining", "rain", "forecast"]):
        if " in " in c:
            city = c.rsplit(" in ", 1)[1].strip(" ?.!,'\"")
            response = get_weather(city)
        else:
            response = "Please tell me the city name."

    else:
        response = aiProcess(c)

    if voice:
        speak(response)

    return response

if __name__ == "__main__":
    speak("Initializing Jarvis....")
    while True:
        print("Recognizing...")
        try:
            with sr.Microphone() as source:
                print("Listening.....")
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=5)
            word = recognizer.recognize_google(audio)

            if "jarvis" in word.lower():
                speak("Yes Sir")
                with sr.Microphone() as source:
                    print("Jarvis Active.....")
                    audio = recognizer.listen(source, timeout=3, phrase_time_limit=5)
                try:
                    command = recognizer.recognize_google(audio)
                    processCommand(command)
                except sr.UnknownValueError:
                    print("Could not understand the command")
                except sr.RequestError as e:
                    print(f"API error: {e}")

        except sr.WaitTimeoutError:
            print("Listening timed out, no speech detected")
        except sr.UnknownValueError:
            print("Could not understand wake word")
        except Exception as e:
            print("Error: {0}".format(e))


        #  python gui.py
        #  cd Jarvis