import os
import requests
from gtts import gTTS
import urllib.parse
import sys
import random

# --- CONFIGURATION ---
WHATSAPP_TOKEN = os.environ["WHATSAPP_TOKEN"]
PHONE_ID = os.environ["PHONE_NUMBER_ID"]
TO_NUMBER = os.environ["RECIPIENT_NUMBER"] 

# TEMPLATE NAME (Keep your working one)
TEMPLATE_NAME = "vocab_list_5" 
TEMPLATE_LANG = "en_US"

# --- RANDOM TOPIC GENERATOR ---
TOPICS = [
    "Nature and Environment", "Business and Leadership", "Deep Emotions", 
    "Technology and Future", "Art and Creativity", "Travel and Adventure", 
    "Science and Space", "History and Culture", "Food and Taste", 
    "Philosophy and Wisdom", "Music and Sound", "Architecture",
    "Psychology", "Mystery and Secrets", "War and Peace"
]

def get_content():
    # 1. Pick a random topic
    todays_topic = random.choice(TOPICS)
    print(f"🤖 Topic for today: {todays_topic}")
    
    # 2. Add a random seed number so the AI never gives the exact same answer twice
    random_seed = random.randint(1, 10000)

    # 3. Construct the prompt with the Topic + Seed
    prompt = f"Teach me 5 advanced English words related to '{todays_topic}'. Format exactly: Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. ||| Word - Meaning. (Seed: {random_seed})"
    
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://text.pollinations.ai/{encoded_prompt}"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            full_text = response.text
            parts = full_text.split("|||")
            clean_parts = [p.strip() for p in parts if p.strip()]
            
            # Ensure we have 5 parts
            while len(clean_parts) < 5:
                clean_parts.append(f"Bonus: Learn more about {todays_topic}!")
            
            # Add the topic name to the first word so you know the theme
            clean_parts[0] = f"(Topic: {todays_topic}) " + clean_parts[0]
            
            return clean_parts[:5]
    except:
        pass
    
    return [
        "Resilience - Recover quickly.",
        "Serendipity - Happy accident.",
        "Ephemeral - Short-lived.",
        "Eloquent - Speaks well.",
        "Solitude - Being alone."
    ]

def create_audio(word_list):
    # Read the words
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
    
    # SEND THE 5-SLOT TEMPLATE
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
                    "parameters": [
                        {"type": "text", "text": word_list[0][:150]},
                        {"type": "text", "text": word_list[1][:150]},
                        {"type": "text", "text": word_list[2][:150]},
                        {"type": "text", "text": word_list[3][:150]},
                        {"type": "text", "text": word_list[4][:150]}
                    ]
                }
            ]
        }
    }
    requests.post(url, headers=headers, json=data_template)

    # SEND AUDIO (Best Effort)
    if media_id:
        data_audio = {
            "messaging_product": "whatsapp",
            "to": TO_NUMBER,
            "type": "audio",
            "audio": {"id": media_id}
        }
        requests.post(url, headers=headers, json=data_audio)

if __name__ == "__main__":
    words_array = get_content()
    audio_file = create_audio(words_array)
    media_id = upload_media(audio_file)
    send_sequence(media_id, words_array)
    print("Done!")
