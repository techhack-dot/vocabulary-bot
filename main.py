import os
import requests
from gtts import gTTS
import urllib.parse

# --- CONFIGURATION ---
# NOTICE: We do NOT need an AI Key anymore! Just WhatsApp.
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

def get_content():
    print("🤖 Asking Pollinations AI (Powered by GPT)...")
    
    # The Prompt
    prompt = "Teach me 5 useful English words. Format as a numbered list: Word - Meaning - Sentence. Do not use bold text."
    
    # Encode the prompt for the URL (Turns spaces into %20, etc.)
    encoded_prompt = urllib.parse.quote(prompt)
    
    # The Magic URL - No Key Needed
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        
        if response.status_code == 200:
            text = response.text
            print("✅ AI Success!")
            return text, text
        else:
            print(f"❌ Pollinations Error: {response.status_code}")
            raise Exception("AI Error")
            
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return "1. Resilience - Ability to recover.\n2. Serendipity - Happy accident.", "Backup"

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
        # Check if upload actually worked
        if response.status_code != 200:
            print(f"❌ WhatsApp Upload Error: {response.text}")
            return None
        return response.json()['id']
    except Exception as e:
        print(f"❌ WhatsApp Upload Connection Error: {e}")
        return None

def send_direct_messages(media_id, message_text):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}

    # 1. SEND AUDIO
    if media_id:
        print("📤 Sending Audio...")
        requests.post(url, headers=headers, json={
            "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "audio", "audio": {"id": media_id}
        })
    
    # 2. SEND TEXT
    print("📤 Sending Text...")
    requests.post(url, headers=headers, json={
        "messaging_product": "whatsapp", "to": TO_NUMBER, "type": "text", "text": {"body": message_text}
    })

if __name__ == "__main__":
    # 1. Get automated content
    text_data, audio_data = get_content()
    
    # 2. Create MP3
    print("🎙️ Generating Voice...")
    audio_file = create_audio(audio_data)
    
    # 3. Upload to WhatsApp
    print("☁️ Uploading...")
    media_id = upload_media(audio_file)
    
    # 4. Send
    send_direct_messages(media_id, text_data)
    print("✅ Done! Check your phone.")
