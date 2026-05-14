import speech_recognition as sr
import pyttsx3
import ollama

engine = pyttsx3.init()

messages = [
    {
        "role": "system",
        "content": (
            "You are a smart AI voice assistant. "
            "Give short, accurate and natural replies. "
            "Remember user information correctly. "
            "Do not create fake conversations. "
            "Never change the user's name."
        )
    }
]

def speak(text):
    print("AI:", text)
    engine.say(text)
    engine.runAndWait()

recognizer = sr.Recognizer()

print("Voice Assistant Started...")

while True:

    try:
        with sr.Microphone() as source:

            print("Listening...")
            audio = recognizer.listen(source)

            text = recognizer.recognize_google(audio)

            print("You:", text)

            if text.lower() == "exit":
                speak("Goodbye")
                break

            messages.append(
                {
                    "role": "user",
                    "content": text
                }
            )

            response = ollama.chat(
                model="phi3",
                messages=messages
            )

            reply = response["message"]["content"]

            messages.append(
                {
                    "role": "assistant",
                    "content": reply
                }
            )

            speak(reply)

    except Exception as e:
        print(e)