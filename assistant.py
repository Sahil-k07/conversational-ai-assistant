"""
=========================================================
===         ENHANCED PYTHON DIGITAL ASSISTANT         ===
=========================================================
This assistant can perform the following commands:
--- CORE COMMANDS ---
* Wake Word: "assistant" (activates command mode)
* Sleep: "go to sleep" / "stop listening" (returns to standby)
* Exit: "exit" / "goodbye" / "terminate" (stops the script)

--- INFO & SEARCH ---
* Wikipedia: "who is [person]" / "what is [thing]" / "what's [thing]"
* Google Search: "search for [query]"
* Weather: "what's the weather in [city]"
* News: "tell me the news" / "what's in the news"
* Time: "what's the time" / "the time"
* Date: "what's the date" / "the date"
* Day: "what day is it" / "the day"

--- ACTIONS & APPS ---
* Open Website: "open youtube" / "open google"
* Open App: "open notepad" / "open calculator" / "open code"
* Play Music: "play music" (prompts for music folder on first use)
* Set Reminder: "remind me to [task] in [number] [minutes/seconds]"
* Tell a Joke: "tell me a joke" / "joke"
"""

import pyttsx3
import speech_recognition as sr
import datetime
import wikipedia
import webbrowser
import os
import random
import re 
import json
import pyjokes
import requests 
import threading 
import time
from colorama import init, Fore, Style
import warnings
from bs4 import GuessedAtParserWarning

# Initialize colorama for terminal styling
init(autoreset=True)

# Hide specific BeautifulSoup warnings triggered by the Wikipedia library
warnings.filterwarnings("ignore", category=GuessedAtParserWarning) 

# Thread-safe lock for speaking to prevent audio overlap
speech_lock = threading.Lock()

# --- Configuration File Handling ---
CONFIG_FILE = 'assistant_config.json'

def load_config():
    """Loads configuration from a JSON file."""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_config(config_data):
    """Saves configuration to a JSON file."""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config_data, f, indent=4)

# Load existing config or create a new one
config = load_config()
MUSIC_DIR = config.get('music_dir', None)
WEATHER_API_KEY = config.get('weather_api_key', None)
NEWS_API_KEY = config.get('news_api_key', None)
DEFAULT_CITY = config.get('default_city', 'Patiala')

# --- TTS Engine Initialization ---
try:
    engine = pyttsx3.init()
    voices = engine.getProperty('voices')
    if len(voices) > 1:
        engine.setProperty('voice', voices[1].id)
except Exception as e:
    print(f"{Fore.RED}Error initializing text-to-speech engine: {e}")
    print(f"{Fore.YELLOW}Voice output will be disabled.")
    engine = None

def speak(audio):
    """Speaks the provided text and prints it in color (thread-safe)."""
    with speech_lock:
        print(Fore.CYAN + "Assistant: " + audio)
        if engine:
            try:
                engine.say(audio)
                engine.runAndWait()
            except Exception as e:
                print(f"{Fore.RED}Error during speech: {e}")

def greet():
    """Greets the user based on the time of day."""
    hour = int(datetime.datetime.now().hour)
    if 0 <= hour < 12:
        speak("Good Morning!")
    elif 12 <= hour < 18:
        speak("Good Afternoon!")
    else:
        speak("Good Evening!")
    speak("I am awake and ready for commands.")

def take_command():
    """Takes microphone input from the user and returns string output."""
    recognizer = sr.Recognizer()
    
    with sr.Microphone() as source:
        print(Fore.YELLOW + "\nListening for command...")
        recognizer.pause_threshold = 1
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            print(Fore.GREEN + "Recognizing...")
            query = recognizer.recognize_google(audio, language='en-in')
            print(Fore.YELLOW + f"User said: {query}\n")
            return query.lower()
            
        except sr.UnknownValueError:
            speak("I'm sorry, I didn't catch that. Please try again.")
            return "none"
        except sr.RequestError as e:
            speak(f"Could not request results from Google service; {e}")
            return "none"
        except sr.WaitTimeoutError:
            speak("Listening timed out.")
            return "none"
        except Exception as e:
            print(f"Speech recognition error: {e}")
            speak("I'm having trouble understanding. Please say that again.")
            return "none"

def listen_for_wake_word():
    """Silently listens for the wake word."""
    recognizer = sr.Recognizer()
    
    with sr.Microphone() as source:
        recognizer.pause_threshold = 1
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=3)
            query = recognizer.recognize_google(audio, language='en-in')
            return query.lower()
        except (sr.UnknownValueError, sr.WaitTimeoutError, sr.RequestError):
            return ""
        except Exception as e:
            print(f"Wake word listening error: {e}")
            return ""

# --- First-Time Setup Functions ---

def get_music_dir():
    """Asks user for music directory and saves it."""
    global MUSIC_DIR
    speak("I need to know where your music is stored. Please tell me the full path to your music folder.")
    speak("For example: C:\\Users\\YourName\\Music")
    
    while True:
        path_input = input(Fore.GREEN + "Enter music path: ")
        if os.path.isdir(path_input):
            MUSIC_DIR = path_input
            config['music_dir'] = MUSIC_DIR
            save_config(config)
            speak(f"Great! I've saved {path_input} as your music directory.")
            return MUSIC_DIR
        else:
            speak("That doesn't seem to be a valid directory. Please try again.")

def get_api_key(service_name, url):
    """Asks user for a missing API key and saves it."""
    global config, WEATHER_API_KEY, NEWS_API_KEY
    
    speak(f"To use the {service_name} feature, I need an API key.")
    speak(f"You can get a free one from {url}")
    speak("Please paste your API key here and press Enter.")
    
    api_key = input(Fore.GREEN + f"Enter {service_name} API Key: ")
    
    if service_name == "Weather":
        config['weather_api_key'] = api_key
        WEATHER_API_KEY = api_key
    elif service_name == "News":
        config['news_api_key'] = api_key
        NEWS_API_KEY = api_key
        
    save_config(config)
    speak("Thank you. I've saved the key and won't ask for it again.")
    return api_key

def get_default_city():
    """Asks user for their default city for weather."""
    global config, DEFAULT_CITY
    speak("What city should I use as your default for weather?")
    city = input(Fore.GREEN + "Enter default city: ")
    config['default_city'] = city
    DEFAULT_CITY = city
    save_config(config)
    speak(f"Got it. I'll use {city} as your default.")
    return city

# --- Core Feature Functions ---

def get_weather(city):
    """Fetches and speaks the weather for a given city."""
    global WEATHER_API_KEY, DEFAULT_CITY
    if not WEATHER_API_KEY:
        WEATHER_API_KEY = get_api_key("Weather", "openweathermap.org")
    
    if not city:
        speak("Which city's weather would you like?")
        city = take_command()
        if city == "none":
            if not DEFAULT_CITY:
                DEFAULT_CITY = get_default_city()
            speak(f"I'll use your default city, {DEFAULT_CITY}.")
            city = DEFAULT_CITY

    base_url = "http://api.openweathermap.org/data/2.5/weather?"
    complete_url = f"{base_url}appid={WEATHER_API_KEY}&q={city}&units=metric"
    
    try:
        response = requests.get(complete_url)
        data = response.json()
        
        if data["cod"] != "404":
            main = data["main"]
            weather_desc = data["weather"][0]["description"]
            temp = main["temp"]
            feels_like = main["feels_like"]
            
            speak(f"The weather in {city} is currently {weather_desc}.")
            speak(f"The temperature is {temp} degrees Celsius, but it feels like {feels_like}.")
        else:
            speak(f"Sorry, I couldn't find the weather for {city}.")
    except Exception as e:
        speak("Sorry, I'm having trouble connecting to the weather service.")
        print(f"{Fore.RED}Weather Error: {e}")

def get_news():
    """Fetches and speaks top news headlines."""
    global NEWS_API_KEY
    if not NEWS_API_KEY:
        NEWS_API_KEY = get_api_key("News", "newsapi.org")
        
    base_url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={NEWS_API_KEY}"
    
    try:
        response = requests.get(base_url)
        data = response.json()
        
        if data["status"] == "ok":
            articles = data["articles"]
            speak("Here are the top 3 news headlines:")
            for i in range(3):
                title = articles[i]["title"]
                speak(f"Headline {i+1}: {title}")
        else:
            speak("Sorry, I'm having trouble fetching the news right now.")
    except Exception as e:
        speak("Sorry, I'm having trouble connecting to the news service.")
        print(f"{Fore.RED}News Error: {e}")

def speak_reminder(task):
    """Called by the timer to speak the reminder."""
    speak(f"This is a reminder: {task}")

def set_reminder(task, delay_seconds):
    """Sets a reminder in a new thread."""
    speak(f"Okay, I will remind you to {task} in {delay_seconds} seconds.")
    t = threading.Timer(delay_seconds, speak_reminder, args=[task])
    t.start()

# --- Main Execution ---
if __name__ == "__main__":
    
    # Outer loop: Listens for the wake word
    while True:
        print(Fore.GREEN + "\nAssistant is in standby mode. Say 'assistant' to wake me up...")
        wake_query = listen_for_wake_word()
        
        if "assistant" in wake_query:
            greet()
            
            # Inner loop: Listens for commands
            while True:
                query = take_command()

                if query == "none":
                    continue

                # --- CORE COMMANDS ---
                if 'go to sleep' in query or 'stop listening' in query or 'stop' in query:
                    speak("Going to sleep. Say 'assistant' to wake me up.")
                    break  

                elif 'exit' in query or 'goodbye' in query or 'good bye' in query or 'terminate' in query:
                    speak("Goodbye! Shutting down.")
                    exit() 

                # --- INFO & SEARCH ---
                elif 'weather' in query:
                    match = re.search(r'weather in (.+)', query)
                    if match:
                        city = match.group(1).strip()
                        get_weather(city)
                    else:
                        if not DEFAULT_CITY:
                            DEFAULT_CITY = get_default_city()
                        get_weather(DEFAULT_CITY)
                
                elif 'wikipedia' in query or \
                     query.startswith('who is') or query.startswith("who's") or \
                     query.startswith('what is') or query.startswith("what's"):
                    
                    speak('Searching Wikipedia...')
                    search_query = query.replace("wikipedia", "").strip()
                    question_starters = ["who is", "who's", "what is", "what's"]
                    for starter in question_starters:
                        if search_query.startswith(starter):
                            search_query = search_query.replace(starter, "", 1).strip()
                            break
                    
                    if not search_query:
                        speak("What would you like me to search for on Wikipedia?")
                        continue

                    try:
                        results = wikipedia.summary(search_query, sentences=2)
                        speak("According to Wikipedia")
                        speak(results)
                    except wikipedia.exceptions.PageError:
                        speak(f"Sorry, I could not find any Wikipedia page for '{search_query}'")
                    except wikipedia.exceptions.DisambiguationError:
                        speak(f"'{search_query}' could refer to multiple things.")

                elif 'search for' in query:
                    search_term = query.replace("search for", "").strip()
                    if search_term:
                        url = f"https://www.google.com/search?q={search_term}"
                        webbrowser.open(url)
                        speak(f"Here are the search results for {search_term}")
                    else:
                        speak("What would you like me to search for?")

                elif 'news' in query:
                    get_news()

                elif 'the time' in query:
                    strTime = datetime.datetime.now().strftime("%I:%M %p") 
                    speak(f"The time is {strTime}")
                
                elif 'the date' in query:
                    strDate = datetime.datetime.now().strftime("%B %d, %Y") 
                    speak(f"Today's date is {strDate}")
                    
                elif 'what day is it' in query or 'the day' in query:
                    strDay = datetime.datetime.now().strftime("%A") 
                    speak(f"Today is {strDay}")

                # --- ACTIONS & APPS ---
                elif 'open youtube' in query:
                    webbrowser.open("https://www.youtube.com")
                    speak("Opening YouTube")

                elif 'open google' in query:
                    webbrowser.open("https://www.google.com")
                    speak("Opening Google")

                elif 'open notepad' in query:
                    speak("Opening Notepad")
                    os.system('start notepad.exe')
                    
                elif 'open calculator' in query:
                    speak("Opening Calculator")
                    os.system('start calc.exe')
                
                elif 'open code' in query:
                    speak("Opening VS Code")
                    os.system('start code') 

                elif 'play music' in query:
                    if not MUSIC_DIR:
                        MUSIC_DIR = get_music_dir()
                    
                    if MUSIC_DIR:
                        try:
                            songs = [s for s in os.listdir(MUSIC_DIR) if s.endswith(('.mp3', '.wav'))]
                            if songs:
                                random_song = random.choice(songs)
                                song_path = os.path.join(MUSIC_DIR, random_song)
                                os.startfile(song_path)
                                speak(f"Playing {random_song.split('.')[0]}")
                            else:
                                speak("I couldn't find any music files in your directory.")
                        except Exception as e:
                            speak(f"Error playing music: {e}")
                            speak("I might have the wrong music directory. Let's set it again.")
                            MUSIC_DIR = get_music_dir() 

                elif 'remind me' in query:
                    match = re.search(r'remind me to (.+?) in (\d+) (minute|minutes|second|seconds)', query)
                    if match:
                        task = match.group(1).strip()
                        number = int(match.group(2))
                        unit = match.group(3)
                        
                        if 'minute' in unit:
                            delay = number * 60
                        else:
                            delay = number
                            
                        set_reminder(task, delay)
                    else:
                        speak("I didn't catch the full reminder. Please say it again in the format: 'remind me to [task] in [number] [minutes or seconds]'")

                # --- Fun ---
                elif 'tell me a joke' in query or 'joke' in query:
                    joke = pyjokes.get_joke(language='en', category='neutral')
                    speak(joke)

                # --- Fallback ---
                else:
                    speak("I'm sorry, I don't understand that command. Please try again.")