import os
import requests
from gtts import gTTS
import urllib.parse

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# *** UPDATE THIS TO YOUR EXACT TEMPLATE NAME ***
# (Check WhatsApp Manager to get the exact name, e.g., morning_vocab_final)
TEMPLATE_NAME = "morning_vocab_final" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    prompt = "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. Do not use bold text."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text, response.text
    except:
        pass
    return "1. Resilience - Ability to recover.", "Backup"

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

def send_daily_routine(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # 1. SEND THE TEMPLATE (TEXT) - This opens the door
    print("📤 Sending Template...")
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
                    "parameters": [{"type": "text", "text": message_text[:1000]}]
                }
            ]
        }
    }
    r1 = requests.post(url, headers=headers, json=data_template)
    print(f"Template Response: {r1.json()}")

    # 2. SEND THE AUDIO (Separately)
    # Note: This might fail if the 24h window is strictly closed, but the text will arrive!
    if media_id:
        print("📤 Sending Audio...")
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        r2 = requests.post(url, headers=headers, json=data_audio)
        print(f"Audio Response: {r2.json()}")

if __name__ == "__main__":
    text_data, audio_data = get_content()
    audio_file = create_audio(audio_data)
    media_id = upload_media(audio_file)
    send_daily_routine(media_id, text_data)
    print("Done!")
