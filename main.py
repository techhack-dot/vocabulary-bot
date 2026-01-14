import os
import requests
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

def get_content():
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence."}]
        }]
    }

    # --- STRATEGY 1: Try Gemini 2.0 (Newest) ---
    print("🔄 Trying Model 1: Gemini 2.0...")
    url1 = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
    try:
        response = requests.post(url1, headers=headers, json=payload)
        if response.status_code == 200:
            print("✅ Success with Gemini 2.0")
            text = response.json()['candidates'][0]['content']['parts'][0]['text']
            return text, text
    except:
        print("❌ Model 1 Failed.")

    # --- STRATEGY 2: Try Gemini 1.5 (Standard Stable) ---
    print("🔄 Trying Model 2: Gemini 1.5 Flash...")
    # Note: Using 'v1' endpoint instead of 'v1beta' which is more stable for 1.5
    url2 = f"https://generativelanguage.googleapis.com/v1/models/gemini-1.5-flash:generateContent?key={GEMINI_KEY}"
    try:
        response = requests.post(url2, headers=headers, json=payload)
        if response.status_code == 200:
            print("✅ Success with Gemini 1.5")
            text = response.json()['candidates'][0]['content']['parts'][0]['text']
            return text, text
    except:
        print("❌ Model 2 Failed.")

    # --- STRATEGY 3: Try Gemini Pro (Old Reliable) ---
    print("🔄 Trying Model 3: Gemini Pro...")
    url3 = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={GEMINI_KEY}"
    try:
        response = requests.post(url3, headers=headers, json=payload)
        if response.status_code == 200:
            print("✅ Success with Gemini Pro")
            text = response.json()['candidates'][0]['content']['parts'][0]['text']
            return text, text
    except:
        print("❌ Model 3 Failed.")

    # --- FAILURE: Use Backup ---
    print("⚠️ All AI Models failed. Using Backup.")
    backup = "1. Resilience - Ability to recover.\n2. Serendipity - Happy accident."
    return backup, backup

def create_audio(script):
    tts = gTTS(text=script, lang='en', slow=False) 
    filename = "lesson.mp3"
    tts.save(filename)
    return filename

def upload_media(filename):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/media"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}
    files = {
        'file': (filename, open(filename, 'rb'), 'audio/mpeg'),
        'type': (None, 'audio/mpeg'),
        'messaging_product': (None, 'whatsapp')
    }
    try:
        response = requests.post(url, headers=headers, files=files)
        return response.json().get('id')
    except:
        return None

def send_direct_messages(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    # 1. SEND AUDIO
    if media_id:
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        requests.post(url, headers=headers, json=data_audio)

    # 2. SEND TEXT
    data_text = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "text",
        "text": {"body": message_text[:4000]}
    }
    requests.post(url, headers=headers, json=data_text)

if __name__ == "__main__":
    text_data, audio_data = get_content()
    audio_file = create_audio(audio_data)
    media_id = upload_media(audio_file)
    send_direct_messages(media_id, text_data)
    print("Done!")
