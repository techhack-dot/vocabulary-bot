import os
import requests
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 
TEMPLATE_NAME = "daily_vocabulary"

def get_content():
    # WE MUST USE 2.0. IF THIS GIVES ERROR 429, YOUR KEY IS EMPTY.
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
    headers = {"Content-Type": "application/json"}
    
    # 1. Ask for Text
    payload_text = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. No bold text."}]
        }]
    }
    
    response = requests.post(url, headers=headers, json=payload_text)
    
    # IF GOOGLE FAILS, PRINT THE ERROR
    if response.status_code != 200:
        print(f"GOOGLE ERROR: {response.status_code}")
        print(response.text)
        return "Error", "Error"
        
    clean_text = response.json()['candidates'][0]['content']['parts'][0]['text']

    # 2. Ask for Audio Script
    payload_audio = {
        "contents": [{
            "parts": [{"text": f"Read this list slowly for a student: {clean_text}"}]
        }]
    }
    response_audio = requests.post(url, headers=headers, json=payload_audio)
    audio_script = response_audio.json()['candidates'][0]['content']['parts'][0]['text']
    
    return clean_text, audio_script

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
    response = requests.post(url, headers=headers, files=files)
    return response.json().get('id')

def send_whatsapp(media_id, message_text):
    if not media_id: return
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    data = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": "en_US"},
            "components": [
                {"type": "header", "parameters": [{"type": "audio", "audio": {"id": media_id}}]},
                {"type": "body", "parameters": [{"type": "text", "text": message_text[:1000]}]}
            ]
        }
    }
    requests.post(url, headers=headers, json=data)

if __name__ == "__main__":
    text_data, audio_data = get_content()
    if text_data != "Error":
        audio_file = create_audio(audio_data)
        media_id = upload_media(audio_file)
        send_whatsapp(media_id, text_data)
        print("Done!")
    else:
        # If this prints, check the GOOGLE ERROR logs above
        print("Failed.")
