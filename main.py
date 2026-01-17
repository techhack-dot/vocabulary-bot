import os
import requests
from gtts import gTTS
import urllib.parse
import sys

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# YOUR TEMPLATE NAME
TEMPLATE_NAME = "morning_vocab_final" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # Ask for a short, punchy list
    prompt = "Teach me 3 English words. Format: Word: Meaning."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            return response.text, response.text
    except:
        pass
    return "1. Resilience: Ability to recover. 2. Serendipity: Happy accident.", "Backup"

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
    
    # 1. PREPARE TEXT FOR TEMPLATE
    # WhatsApp Templates HATE "Enter" keys (\n). We must remove them.
    # We replace "Enter" with " | " so it looks like a flat line.
    flat_text = message_text.replace("\n", " | ").replace("*", "")
    
    # 2. SEND THE TEMPLATE (With the Words INSIDE)
    print("📤 Sending Template with Words...")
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
                    "parameters": [{"type": "text", "text": flat_text[:1000]}]
                }
            ]
        }
    }
    r1 = requests.post(url, headers=headers, json=data_template)
    print(f"Template Response: {r1.json()}")

    # 3. TRY SENDING AUDIO (Bonus)
    # This will only arrive if you have replied recently.
    if media_id:
        print("📤 Attempting to send Audio...")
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
