import os
import requests
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

def get_content():
    # Attempt to get AI content
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence."}]
        }]
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code == 200:
            text = response.json()['candidates'][0]['content']['parts'][0]['text']
            return text, text
    except:
        pass
        
    # Backup Content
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
    response = requests.post(url, headers=headers, files=files)
    print("Upload Status:", response.json())
    return response.json().get('id')

def send_direct_messages(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    # 1. SEND AUDIO (Directly, no template)
    if media_id:
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        r1 = requests.post(url, headers=headers, json=data_audio)
        print("Audio Sent:", r1.json())

    # 2. SEND TEXT (Directly, no template)
    data_text = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "text",
        "text": {"body": message_text[:4000]}
    }
    r2 = requests.post(url, headers=headers, json=data_text)
    print("Text Sent:", r2.json())

if __name__ == "__main__":
    text_data, audio_data = get_content()
    audio_file = create_audio(audio_data)
    media_id = upload_media(audio_file)
    
    # Send using the new Direct Method
    send_direct_messages(media_id, text_data)
    print("Done!")
