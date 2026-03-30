# 🎙️ Python Voice Assistant

A highly capable, voice-activated digital assistant built in Python. This project features wake-word detection, multi-threaded operations, and integrates with external APIs to provide real-time information and system control.

## 🚀 Project Overview

This assistant was designed to handle a variety of tasks completely hands-free. It features a robust configuration system that dynamically asks for and saves user preferences (like API keys and local directories) on its first run, ensuring the core code remains clean and secure.

### ✨ Key Features
* **Wake-Word Activation:** Silently listens in the background and activates command mode only when the wake word ("assistant") is spoken.
* **API Integrations:** Fetches real-time weather data (OpenWeather API) and top news headlines (NewsAPI).
* **Multi-Threading:** Utilizes Python's `threading` module to set background reminders without freezing the main voice-recognition loop.
* **System Control:** Can launch local applications (VS Code, Notepad, Calculator), play local music, and execute system shutdowns/restarts.
* **Information Retrieval:** Performs Wikipedia summaries and opens Google/YouTube searches dynamically.

## 🛠️ Tech Stack
* **Language:** Python
* **Voice Engine:** `SpeechRecognition` (Google Web Speech API) and `pyttsx3` (Offline Text-to-Speech)
* **Data Retrieval:** `requests`, `beautifulsoup4`, `wikipedia`
* **Utilities:** `colorama` (terminal UI), `pyjokes`, `threading`

## ⚙️ Installation & Usage

**1. Clone the repository**
```bash
git clone [https://github.com/YOUR_USERNAME/conversational-ai-assistant.git](https://github.com/YOUR_USERNAME/conversational-ai-assistant.git)
cd conversational-ai-assistant