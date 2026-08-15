import serial
import pyttsx3
import ollama
import threading
import time

# --- CONFIG ---
# Change this to the result from the 'ls' command above
SERIAL_PORT = '/dev/cu.usbmodem1101'
BAUD_RATE = 9600

# Initialize Voice
engine = pyttsx3.init()
engine.setProperty('rate', 210) 

def speak(text):
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()

# --- THE SENTRY THREAD (Watches for Intruders) ---
def monitor_arduino():
    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line == "INTRUDER_ALERT":
                    # Priority alert! This interrupts anything else
                    speak("Hey! Intruder detected!")
    except:
        print("Serial Error: Make sure the Arduino is connected and IDE is closed.")

# Start the Arduino monitor in the background
threading.Thread(target=monitor_arduino, daemon=True).start()

# --- THE INTERACTIVE BRAIN (Handles your response) ---
def jarvis_brain():
    speak("Systems online. I am standing by for your commands, Sir.")
    
    while True:
        user_input = input("You: ") # This is where you "give it a response"
        
        if user_input.lower() in ["exit", "quit", "goodnight"]:
            speak("Understood. Powering down systems.")
            break
            
        # Send your response to the AI (Ollama)
        try:
            response = ollama.chat(model='llama3', messages=[
                {'role': 'system', 'content': 'You are Jarvis. Be helpful, witty, and concise.'},
                {'role': 'user', 'content': user_input},
            ])
            
            ai_reply = response['message']['content']
            speak(ai_reply)
        except Exception as e:
            speak("I am having trouble accessing my local brain at the moment.")

if __name__ == "__main__":
    jarvis_brain()