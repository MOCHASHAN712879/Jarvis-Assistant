# ears.py
from faster_whisper import WhisperModel
import pyaudio, wave, os, numpy as np, time

# Load model
print("Loading Whisper Model (Ears)...")
model = WhisperModel("tiny.en", device="cpu", compute_type="int8")
print("Ears: READY (Fast Interrupt Mode)")

def listen():
    # Detect if Jarvis is currently speaking
    is_talking = os.path.exists("jarvis_is_talking.lock")
    
    CHUNK, RATE, SILENCE_LIMIT = 1024, 16000, 0.6 
    p = pyaudio.PyAudio()
    
    # Handle Mac audio context errors
    stream = None
    for i in range(5):
        try:
            stream = p.open(format=pyaudio.paInt16, channels=1, rate=RATE, input=True, frames_per_buffer=CHUNK)
            break
        except:
            if i == 4: return
            time.sleep(0.2)

    frames = []
    talking = False
    silent_chunks = 0

    while True:
        try:
            data = stream.read(CHUNK, exception_on_overflow=False)
            frames.append(data)
            peak = np.abs(np.frombuffer(data, dtype=np.int16)).max()
            
            if peak > 500: # Hearing sound
                talking = True
                silent_chunks = 0
            elif talking:
                silent_chunks += 1
                if silent_chunks > int(RATE / CHUNK * SILENCE_LIMIT): break
            
            # If Jarvis starts talking while we are recording, stop and clear
            if not is_talking and os.path.exists("jarvis_is_talking.lock"):
                break
        except: break
    
    if stream:
        stream.stop_stream()
        stream.close()
    p.terminate()

    if not talking or len(frames) < 10: return

    wf = wave.open("temp.wav", 'wb')
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(RATE)
    wf.writeframes(b''.join(frames)); wf.close()
    
    segments, _ = model.transcribe("temp.wav", beam_size=1)
    text = " ".join([s.text for s in segments]).strip().lower()
    
    if text:
        # INTERRUPT LOGIC: If he is talking, ONLY process 'stop'
        if os.path.exists("jarvis_is_talking.lock"):
            if any(w in text for w in ["stop", "shut up", "cancel", "terminate"]):
                print("🛑 INTERRUPT DETECTED")
                with open("signal.txt", "w") as f: f.write("stop")
        else:
            print(f"Heard: {text}")
            if any(w in text for w in ["jarvis", "morning", "wake up", "hey"]):
                with open("signal.txt", "w") as f: f.write(text)

if __name__ == "__main__":
    while True:
        try: listen()
        except: time.sleep(0.1)