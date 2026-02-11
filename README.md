# 📚 Automated WhatsApp Vocabulary Agent

A fully automated AI agent that sends **5 advanced English vocabulary words** along with **audio pronunciation** to your WhatsApp every morning.

It runs entirely for **FREE** using GitHub Actions, Pollinations AI, and the WhatsApp Cloud API. No server, no hosting fees, and no credit card required.

---

## 🚀 Features

-   **100% Free:** Leverages the WhatsApp Business Free Tier and Open-Source AI.
-   **Fully Automated:** Runs on a schedule (Cron Job) via GitHub Actions.
-   **AI-Powered:** Fetches fresh, non-repeating words daily using **Pollinations.ai** (GPT Wrapper).
-   **Audio Pronunciation:** Generates voice notes using `gTTS` (Google Text-to-Speech).
-   **Smart Delivery:** Uses WhatsApp Templates to bypass the 24-hour marketing rule for text delivery.

---

## 🛠️ Tech Stack

-   **Language:** Python 3.x
-   **Automation:** GitHub Actions (Ubuntu Runner)
-   **AI Model:** Pollinations.ai (No API Key required)
-   **Messaging:** WhatsApp Cloud API (Meta)
-   **Audio:** gTTS Library

---

## ⚙️ Setup Guide

### 1. Meta (WhatsApp) Configuration

1.  Create an app on [Meta for Developers](https://developers.facebook.com/).
2.  Add the **WhatsApp** product.
3.  **Critical:** Generate a **Permanent Access Token** (System User) to avoid daily expiration.
4.  **Create the Template:**
    *   Go to WhatsApp Manager > Message Templates.
    *   **Category:** Marketing
    *   **Name:** `vocab_list_5`
    *   **Language:** English (US)
    *   **Body:**
        ```text
        Good morning! Here are your 5 daily words:

        1. {{1}}
        2. {{2}}
        3. {{3}}
        4. {{4}}
        5. {{5}}

        Happy Learning!
        ```

### 2. GitHub Secrets

Go to your Repository **Settings** -> **Secrets and variables** -> **Actions** and add these 3 secrets:

| Secret Name | Value |
| :--- | :--- |
| `WHATSAPP_TOKEN` | Your Permanent System User Token (starts with `EAA...`) |
| `PHONE_NUMBER_ID` | Found in WhatsApp API Setup (e.g., `1005...`) |
| `RECIPIENT_NUMBER` | Your phone number with country code (e.g., `919999999999`) |

### 3. Schedule Configuration

The bot uses a Cron timer in `.github/workflows/daily_bot.yml`.
The default is set to run at **8:00 AM IST** (Indian Standard Time).

```yaml
on:
  schedule:
    # 02:30 UTC = 08:00 AM IST
    - cron: '30 2 * * *'
```

### 4. How It Works (Logic Flow)
1. **Wake Up:** GitHub Actions triggers the workflow at the scheduled time.

2. **Generate:** The script calls Pollinations.ai to generate 5 words based on a random topic (e.g., Business, Nature, Emotion) to ensure variety.

3. **Process:**
   * Splits the AI response into 5 distinct parts to fit the WhatsApp Template.
   * Generates an MP3 file (lesson.mp3) using gTTS.

4. **Upload:** The MP3 is uploaded to WhatsApp servers to get a valid MEDIA_ID.

5. **Deliver:**
    
    Step 1: Sends the Text Template (Guaranteed delivery).
    
    Step 2: Sends the Audio File (Direct message).


### 5. Project Structure
        ├── .github/workflows
        │   └── daily_bot.yml    # The automation timer
        ├── main.py              # The core logic (AI, Audio, WhatsApp)
        ├── requirements.txt     # Python dependencies
        └── README.md            # Documentation


## 📊 Workflow Diagram

```mermaid
graph TD
    A[🕒 8:00 AM Timer] -->|Triggers| B(GitHub Actions Runner)
    B -->|Executes| C{main.py Script}
    
    subgraph "Content Generation"
    C -->|Generates Prompt| D[Random Topic + Seed]
    D -->|API Request| E[Pollinations.ai]
    E -->|Returns Text| F[Parse & Clean Words]
    F -->|Failover Check| G{AI Success?}
    G -- No --> H[Load Backup List]
    G -- Yes --> I[Format List for WhatsApp]
    end

    subgraph "Audio Processing"
    I -->|Text-to-Speech| J[gTTS Library]
    J -->|Generates| K[lesson.mp3]
    K -->|POST Request| L[WhatsApp Media API]
    L -->|Returns| M[Media ID]
    end

    subgraph "Message Delivery"
    I -->|Step 1: Text Template| N[WhatsApp Cloud API]
    M -->|Step 2: Audio File| N
    end

    N -->|Delivers| O((👤 User WhatsApp))
```
