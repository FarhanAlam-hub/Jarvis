import speech_recognition as sr
import webbrowser
import pyttsx3
import musiclibrary
import os
from openai import OpenAI
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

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

    elif "volume" in c:
            try:
                level = int(''.join(filter(str.isdigit, c)))
                level = max(0, min(level, 100))

                set_volume(level)
                response = f"Volume set to {level}%"

            except ValueError:
                response = "Please specify a volume between 0 and 100."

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