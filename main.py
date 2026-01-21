import os
import requests
from gtts import gTTS
import urllib.parse
import time

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# *** USING YOUR WORKING 5-SLOT TEMPLATE ***
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

def get_content():
    print("🤖 Asking Pollinations AI...")
    # Request 5 words separated by ||| so we can split them perfectly
    prompt = "Teach me 5 useful English words. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning."
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            full_text = response.text
            # Split by the separator to get a list
            parts = full_text.split("|||")
            # Clean up spaces
            clean_parts = [p.strip() for p in parts if p.strip()]
            
            # Pad with backups if AI gives less than 5
            while len(clean_parts) < 5:
                clean_parts.append("Bonus: Review previous words!")
            
            return clean_parts[:5]
    except:
        pass
    
    # Backup list
    return [
        "Resilience - Recover quickly.",
        "Serendipity - Happy accident.",
        "Ephemeral - Short-lived.",
        "Eloquent - Speaks well.",
        "Solitude - Being alone."
    ]

def create_audio(word_list):
    # Create a nice reading script
    script = f"Here are your daily words. 1. {word_list[0]}. 2. {word_list[1]}. 3. {word_list[2]}. 4. {word_list[3]}. 5. {word_list[4]}."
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

def send_sequence(media_id, word_list):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # 1. SEND THE 5-SLOT TEMPLATE
    print("📤 Sending Text Template...")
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
                    "parameters": [
                        {"type": "text", "text": word_list[0][:100]},
                        {"type": "text", "text": word_list[1][:100]},
                        {"type": "text", "text": word_list[2][:100]},
                        {"type": "text", "text": word_list[3][:100]},
                        {"type": "text", "text": word_list[4][:100]}
                    ]
                }
            ]
        }
    }
    requests.post(url, headers=headers, json=data_template)

    # 2. SEND THE AUDIO (Direct)
    if media_id:
        print("⏳ Waiting 2 seconds...")
        time.sleep(2)
        print("📤 Sending Audio...")
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        r = requests.post(url, headers=headers, json=data_audio)
        
        # Log success/fail for audio
        if "error" in r.json():
            print("⚠️ Audio held back (Session closed). Reply 'Hi' to get it next time!")
        else:
            print("✅ Audio Sent!")

if __name__ == "__main__":
    words_array = get_content()
    audio_file = create_audio(words_array)
    media_id = upload_media(audio_file)
    send_sequence(media_id, words_array)
    print("Done!")
