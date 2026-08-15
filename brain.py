# brain.py (POTHULA MASTER EDITION - GitHub Ready)
import os
import time
import ollama
import webbrowser
import subprocess
from datetime import datetime
from tavily import TavilyClient
from dotenv import load_dotenv

# --- 1. SECURE CONFIGURATION ---
load_dotenv()  # Loads the TAVILY_API_KEY from your .env file
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
BOSS_NAME = "Shanmukha Pothula"
LOFI_URL = "https://www.youtube.com/c/LofiGirl/live" 
IS_SLEEPING = False 

try:
    tavily = TavilyClient(api_key=TAVILY_API_KEY)
except:
    tavily = None

# --- 2. THE CLEANING ENGINE (Fixes punctuation and misspellings) ---
def get_clean_app_name(query, trigger_word):
    parts = query.split(trigger_word)
    if len(parts) < 2: return None
    raw_name = parts[1].strip()
    # Strip punctuation Whisper adds
    clean = raw_name.replace(".", "").replace(",", "").replace("!", "").strip().lower()
    
    # Remove Whisper 'filler' words
    fillers = ["is ", "the ", "a ", "an ", "app ", "application ", "s part of ", "is a "]
    for word in fillers:
        if clean.startswith(word):
            clean = clean.replace(word, "", 1)
            
    # Boss's App Dictionary (Fuzzy matching)
    if any(bug in clean for bug in ["roblox", "road locks", "lottrow", "row box", "lantro", "row locks"]):
        return "Roblox"
    if "spotify" in clean: return "Spotify"
    if "chrome" in clean: return "Google Chrome"
    if "calculator" in clean: return "Calculator"
    if "code" in clean or "vs code" in clean: return "Visual Studio Code"
    
    return clean.title()

# --- 3. THE VOICE ENGINE (Interruptible) ---
def speak(text):
    # Lock for ears.py
    with open("jarvis_is_talking.lock", "w") as f: f.write("1")
    print(f"🤖 Jarvis: {text}")
    
    # Using Mac native 'say' so it can be terminated instantly
    clean_text = text.replace('"', '').replace("'", "")
    process = subprocess.Popen(['say', '-v', 'Daniel', '-r', '220', clean_text])
    
    while process.poll() is None:
        if os.path.exists("signal.txt"):
            with open("signal.txt", "r") as f:
                if "stop" in f.read().lower():
                    process.terminate()
                    os.system("pkill say")
                    break
        time.sleep(0.05)
    
    if os.path.exists("jarvis_is_talking.lock"):
        os.remove("jarvis_is_talking.lock")

# --- 4. WEB SEARCH ---
def web_search(query):
    if not tavily: return "Internet search protocols are not configured, Sir."
    try:
        search_result = tavily.search(query=query, search_depth="basic", max_results=1)
        return search_result['results'][0]['content']
    except: return "Unable to reach global archives at the moment."

# --- 5. MAIN OPERATION LOOP ---
print(f"🧠 JARVIS MASTER SYSTEMS: ONLINE | BOSS: {BOSS_NAME}")

if __name__ == "__main__":
    signal_file = "signal.txt"
    if os.path.exists("jarvis_is_talking.lock"): os.remove("jarvis_is_talking.lock")
    
    while True:
        if os.path.exists(signal_file):
            try:
                # Instant acknowledgment chime
                os.system("afplay /System/Library/Sounds/Tink.aiff &")
                
                with open(signal_file, "r") as f:
                    user_query = f.read().strip().lower()
                if os.path.exists(signal_file): os.remove(signal_file)

                # Time & Date Context
                now = datetime.now()
                sys_ctx = f"Time: {now.strftime('%I:%M %p')} | Date: {now.strftime('%A, %B %d')}"

                # PROTOCOL: STOP
                if any(w in user_query for w in ["stop", "shut up", "cancel"]):
                    os.system("pkill say")
                    os.system("afplay /System/Library/Sounds/Glass.aiff &")
                    continue

                # PROTOCOL: WAKE / SLEEP
                if IS_SLEEPING:
                    if "wake up" in user_query or "morning" in user_query:
                        IS_SLEEPING = False
                        speak(f"I am awake and at your service, Mr. Pothula.")
                    continue 

                if "go to sleep" in user_query:
                    speak("Standby mode engaged. I'll be here, Sir.")
                    IS_SLEEPING = True
                    continue

                # PROTOCOL: OPEN APPS
                if any(word in user_query for word in ["open", "launch", "start"]):
                    trigger = "open" if "open" in user_query else "launch" if "launch" in user_query else "start"
                    app = get_clean_app_name(user_query, trigger)
                    if app:
                        speak(f"Opening {app}, Mr. Pothula.")
                        os.system(f"open -a '{app}' 2>/dev/null")
                        continue

                # PROTOCOL: CLOSE APPS
                if any(word in user_query for word in ["turn off", "close", "exit", "clothes"]):
                    trigger = "close" if "close" in user_query else "turn off" if "turn off" in user_query else "clothes"
                    app = get_clean_app_name(user_query, trigger)
                    if app:
                        speak(f"Terminating {app} protocols, Sir.")
                        os.system(f"osascript -e 'quit app \"{app}\"'")
                        continue

                # PROTOCOL: VISUAL GOOGLE SEARCH
                if "google" in user_query or "search for" in user_query:
                    term = user_query.replace("google", "").replace("search for", "").strip()
                    webbrowser.open(f"https://www.google.com/search?q={term}")
                    speak(f"Opening Google results for {term}, Sir.")
                    continue

                # PROTOCOL: MUSIC
                if "play" in user_query or "music" in user_query:
                    webbrowser.open(LOFI_URL)
                    speak(f"Initiating stream, Mr. Pothula. Enjoy.")
                    time.sleep(8)
                    os.system("osascript -e 'tell application \"System Events\" to keystroke \"k\"'")
                    continue

                # PROTOCOL: AI BRAIN
                print(f"👤 {BOSS_NAME}: {user_query}")
                web_ctx = ""
                if any(k in user_query for k in ["who", "what", "weather", "news", "price"]):
                    web_ctx = web_search(user_query)

                prompt = (f"You are Jarvis. Boss: Shanmukha Pothula. "
                          f"Address him as Mr. Pothula or Sir. Sarcastic British wit. "
                          f"Max 20 words. {sys_ctx} Web Context: {web_ctx}")

                response = ollama.chat(model='llama3', messages=[
                    {'role': 'system', 'content': prompt},
                    {'role': 'user', 'content': user_query}
                ])
                speak(response['message']['content'])
                
            except Exception as e:
                print(f"Error: {e}")
        
        time.sleep(0.01)