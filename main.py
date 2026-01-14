import os
import requests
from gtts import gTTS
import sys

# --- LOAD SECRETS ---
GEMINI_KEY = os.environ["GEMINI_API_KEY"].strip() # .strip() removes accidental spaces
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

def get_content():
    print(f"🔑 Testing API Key: {GEMINI_KEY[:5]}... (Checking for spaces)")
    
    # We use the standard stable 1.5 Flash model
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_KEY}"
    
    headers = {"Content-Type": "application/json"}
    payload = {
        "contents": [{
            "parts": [{"text": "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence."}]
        }]
    }

    print("🔄 Connecting to Google...")
    response = requests.post(url, headers=headers, json=payload)
    
    # --- STRICT ERROR CHECKING ---
    if response.status_code != 200:
        print("\n" + "="*30)
        print(f"❌ CRITICAL GOOGLE ERROR: {response.status_code}")
        print("👇 HERE IS THE EXACT REASON FROM GOOGLE:")
        print(response.text) # This prints the full JSON error
        print("="*30 + "\n")
        
        # STOP THE SCRIPT HERE. Do not send backup.
        sys.exit(1) 

    print("✅ Google Success!")
    try:
        text = response.json()['candidates'][0]['content']['parts'][0]['text']
        return text
    except Exception as e:
        print(f"❌ Error reading data: {e}")
        sys.exit(1)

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
    if response.status_code != 200:
        print(f"❌ WhatsApp Upload Error: {response.text}")
        return None
    return response.json().get('id')

def send_direct_message(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}

    # Send Audio
    if media_id:
        requests.post(url, headers=headers, json={
            "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "audio", "audio": {"id": media_id}
        })
    
    # Send Text
    requests.post(url, headers=headers, json={
        "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "text", "text": {"body": message_text}
    })

if __name__ == "__main__":
    content = get_content()
    # If we get here, Google worked
    audio_file = create_audio(content)
    media_id = upload_media(audio_file)
    send_direct_message(media_id, content)
    print("Done!")
