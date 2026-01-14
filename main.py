import os
import requests
import random
from gtts import gTTS

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"]
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 
TEMPLATE_NAME = "daily_vocabulary"

# --- BACKUP LESSON (Used if Google fails) ---
BACKUP_LESSON = """
1. Resilience (noun) - The capacity to recover quickly from difficulties.
Sentence: Her resilience helped her move forward after the failure.

2. Ephemeral (adjective) - Lasting for a very short time.
Sentence: The beauty of the sunset was ephemeral.

3. Serendipity (noun) - The occurrence of events by chance in a happy way.
Sentence: Meeting my best friend was pure serendipity.

4. Eloquent (adjective) - Fluent or persuasive in speaking or writing.
Sentence: He gave an eloquent speech at the wedding.

5. Solitude (noun) - The state of being alone.
Sentence: She enjoyed the peace and solitude of the mountains.
"""

def get_content():
    # DEBUG: Print the first 4 chars of the key to prove it's the new one
    print(f"🔑 Using API Key starting with: {GEMINI_KEY[:4]}...")

    # Try the standard model on the V1 (Stable) endpoint
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_KEY}"
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. No bold text."}]
        }]
    }
    
    try:
        print("🔄 Attempting to contact Google AI...")
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 200:
            print("✅ Google AI Success!")
            text = response.json()['candidates'][0]['content']['parts'][0]['text']
            return text, text # Return text for both message and audio
        else:
            print(f"⚠️ Google AI Failed (Error {response.status_code}). Using Backup Lesson.")
            print(f"Error details: {response.text}")
            return BACKUP_LESSON, BACKUP_LESSON

    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return BACKUP_LESSON, BACKUP_LESSON

def create_audio(script):
    # Clean up script for audio (remove formatting if needed)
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
        response.raise_for_status()
        return response.json()['id']
    except Exception as e:
        print(f"❌ Upload Failed: {e}")
        return None

def send_whatsapp(media_id, message_text):
    if not media_id:
        print("Cannot send message because media upload failed.")
        return

    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    data = {
        "messaging_product": "whatsapp",
        "to": TO_NUMBER,
        "type": "template",
        "template": {
            "name": TEMPLATE_NAME,
            "language": {"code": "en_US"},
            "components": [
                {
                    "type": "header",
                    "parameters": [{"type": "audio", "audio": {"id": media_id}}]
                },
                {
                    "type": "body",
                    "parameters": [{"type": "text", "text": message_text[:1000]}]
                }
            ]
        }
    }
    response = requests.post(url, headers=headers, json=data)
    print(f"📨 WhatsApp Response: {response.json()}")

if __name__ == "__main__":
    # 1. Get Content (AI or Backup)
    text_data, audio_script = get_content()
    
    # 2. Make Audio
    print("🎙️ Generating Audio...")
    audio_file = create_audio(audio_script)
    
    # 3. Upload
    print("☁️ Uploading Audio...")
    media_id = upload_media(audio_file)
    
    # 4. Send
    print("🚀 Sending Message...")
    send_whatsapp(media_id, text_data)
    print("Done! Check your phone.")
