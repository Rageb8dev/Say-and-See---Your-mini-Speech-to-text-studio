import pyaudio
import wave
import matplotlib.pyplot as plt
import numpy as np
from google.cloud import speech
import io

# -----------------------------
# 1. RECORD UNTIL ENTER IS HIT
# -----------------------------
CHUNK = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 44100
OUTPUT_FILE = "speech.wav"

audio = pyaudio.PyAudio()
stream = audio.open(format=FORMAT,
                    channels=CHANNELS,
                    rate=RATE,
                    input=True,
                    frames_per_buffer=CHUNK)

print("Recording... Press ENTER to stop.")
frames = []

try:
    while True:
        data = stream.read(CHUNK)
        frames.append(data)
except KeyboardInterrupt:
    pass

input()  # ENTER stops recording

stream.stop_stream()
stream.close()
audio.terminate()

# -----------------------------
# 2. SAVE RAW AUDIO TO speech.wav
# -----------------------------
wf = wave.open(OUTPUT_FILE, "wb")
wf.setnchannels(CHANNELS)
wf.setsampwidth(audio.get_sample_size(FORMAT))
wf.setframerate(RATE)
wf.writeframes(b"".join(frames))
wf.close()

print(f"Saved audio to {OUTPUT_FILE}")

# -----------------------------
# 3. PLOT WAVEFORM
# -----------------------------
raw = b"".join(frames)
waveform = np.frombuffer(raw, dtype=np.int16)

plt.figure(figsize=(10, 4))
plt.plot(waveform)
plt.title("Audio Waveform")
plt.xlabel("Samples")
plt.ylabel("Amplitude")
plt.show()

# -----------------------------
# 4. GOOGLE SPEECH-TO-TEXT
# -----------------------------
client = speech.SpeechClient()

with io.open(OUTPUT_FILE, "rb") as f:
    content = f.read()

audio_data = speech.RecognitionAudio(content=content)
config = speech.RecognitionConfig(
    encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
    sample_rate_hertz=RATE,
    language_code="en-US"
)

response = client.recognize(config=config, audio=audio_data)

# -----------------------------
# 5. SAVE TRANSCRIPTION
# -----------------------------
transcription = ""

for result in response.results:
    transcription += result.alternatives[0].transcript + "\n"

with open("speech.txt", "w", encoding="utf-8") as f:
    f.write(transcription)

print("\nTRANSCRIPTION:")
print(transcription)
print("Saved transcription to speech.txt")
