import os
import requests
from gtts import gTTS
import urllib.parse
import sys

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# YOUR EXISTING TEMPLATE
TEMPLATE_NAME = "morning_vocab_final" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    prompt = "Teach me 3 useful English words. Format: Word: Meaning."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text
    except:
        pass
    return "Resilience: Ability to recover. Serendipity: Happy accident."

def create_audio(script):
    clean_script = script.replace("\n", ". ")
    tts = gTTS(text=f"Here is your daily lesson. {clean_script}", lang='en', slow=False) 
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

def send_strict_message(media_id, raw_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # --- THE FIX: STRICT CLEANING ---
    # 1. Replace New Lines with a simple dot
    safe_text = raw_text.replace("\n", ". ")
    # 2. Remove Asterisks (Bold doesn't work in variables)
    safe_text = safe_text.replace("*", "")
    # 3. CRITICAL: Remove extra spaces (The cause of your error)
    while "  " in safe_text:
        safe_text = safe_text.replace("  ", " ")
    
    print(f"Sending Clean Text: {safe_text}")

    # 1. SEND TEMPLATE
    data_template = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": TEMPLATE_LANG},
            "components": [
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": safe_text[:1000]}]
                }
            ]
        }
    }
    r1 = requests.post(url, headers=headers, json=data_template)
    print(f"Template Response: {r1.json()}")

    # 2. SEND AUDIO (Will arrive if you replied previously)
    if media_id:
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        requests.post(url, headers=headers, json=data_audio)

if __name__ == "__main__":
    text_data = get_content()
    audio_file = create_audio(text_data)
    media_id = upload_media(audio_file)
    send_strict_message(media_id, text_data)
    print("Done!")
