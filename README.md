# 👨‍👩‍👧‍👧 AI Family Message Board

A smart, "magic" message board for the family kitchen. It replaces the messy whiteboard with a digital dashboard that organizes itself.

**Now optimized for iPad Kiosk Mode! 📱**

## ✨ Features

-   **📝 Smart Notes**: Just jot down anything ("Buy milk", "Soccer practice at 5").
-   **🧠 AI Categorization**: Automatically tags notes as *Shopping*, *Event*, *Reminder*, or *General*.
-   **🗣️ Voice Input**: Tap the mic 🎤 to dictate notes.
-   **☀️ Daily Briefing**: One-tap AI summary of the day's events and to-dos, with **author attribution** (e.g., "Milk requested by Mom").
-   **🍏 Apple Reminders Sync**: Push your *Shopping List* and *Reminders* to your iPhone/Mac with a single click after reviewing the summary.
-   **📱 iPad Kiosk UI**: Big buttons, touch-optimized, and dark/light mode friendly.
-   **🔒 HTTPS**: Secure local access for microphone permissions.

## 🛠️ Project Structure

This is a monolithic **Flask** application:

```text
app/
 ├── agents/       # 🧠 AI Logic (Ollama/OpenAI)
 ├── models/       # 💾 Database (SQLite)
 ├── routes/       # 🛣️ Web Routes
 ├── services/     # ⚙️ Business Logic (Reminders, Notes)
 ├── templates/    # 🎨 HTML Templates (Tailwind + HTMX)
 └── static/       # 🖼️ JS/CSS Assets
run.py            # 🚀 Entry Point
```

## 🚀 Getting Started

### 1. Prerequisites
-   Python 3.10+
-   **Ollama** (for local AI) running `llama3` or `mistral`.
-   **mkcert** (for SSL/HTTPS)

### 2. Installation

1.  **Clone & Install Dependencies**:
    ```bash
    git clone <repo>
    cd ai-message-board
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

2.  **Setup HTTPS (Required for Voice & iPad)**:
    ```bash
    # Install mkcert if you haven't (brew install mkcert nss)
    mkcert -install
    mkcert local-ipad.local localhost 127.0.0.1
    ```
    ### 2.1 Install Certificate on iPad (Crucial) 📱
    1.  **Find the Root CA**: Run `mkcert -CAROOT` to find where the `rootCA.pem` file is stored on your Mac.
    2.  **Transfer to iPad**: AirDrop the `rootCA.pem` file to your iPad.
    3.  **Install Profile**:
        -   Tap **Accept** when the iPad asks to install the profile.
        -   Go to **Settings** -> **Profile Downloaded** (near the top) and tap **Install**.
    4.  **Trust Root**:
        -   Go to **Settings** -> **General** -> **About** -> **Certificate Trust Settings**.
        -   Toggle **ON** for the installed `mkcert` root certificate.
    
    *Without this step, the iPad will block the microphone and the site won't load properly.*
    
    ### 2.2 Environment Variables
    Create a `.env` file:
    ```env
    AI_PROVIDER=ollama
    OLLAMA_MODEL=llama3
    # OPENAI_API_KEY=sk-... (Optional)
    ```

### 3. Running the App

```bash
python run.py
```
-   Access at **https://localhost:5001** (or your Mac's IP).
-   On iPad: `https://<YOUR_MAC_IP>:5001`

### 4. Apple Reminders Sync (iPad Client-Side) 🍏☁️

Since the server runs on the Cloud, the **iPad** must handle the sync using the **Shortcuts** app.

1.  **Create a New Shortcut** on your iPad named exactly **`FamilyBoardSync`**.
2.  **Add Actions**:
    -   **Get Dictionary from Input** (Shortcut Input)
    -   **Get Value for Key `Shopping`** from Dictionary -> Set Variable `ShoppingItems`
    -   **Get Value for Key `Reminder`** from Dictionary -> Set Variable `ReminderItems`
    -   **Repeat with Each** (Item in `ShoppingItems`):
        -   **Add New Reminder** (Title: Repeat Item) to List **Family Shopping**
    -   **Repeat with Each** (Item in `ReminderItems`):
        -   **Add New Reminder** (Title: Repeat Item) to List **Family Reminders**
3.  **Workflow**:
    -   Click **"🍏 Sync to iPad Reminders"**.
    -   iPad will switch to Shortcuts, run the sync, and you can switch back.
    -   The board will auto-clear the synced items.

## ☁️ Deployment: Google Cloud Run

To deploy this app to the cloud (so it's accessible anywhere):

1.  **Install Google Cloud SDK** (`gcloud`) if you haven't.
2.  **Deploy Command**:
    This command deploys the app and securely sets your OpenAI API key.
    
    ```bash
    gcloud run deploy family-board \
      --source . \
      --platform managed \
      --project deft-accord-470016-p8 \
      --region europe-west1 \
      --allow-unauthenticated \
      --set-env-vars="AI_PROVIDER=openai,OPENAI_MODEL=gpt-4o-mini,OPENAI_API_KEY=[YOUR_KEY_HERE]"
    ```
    
    *   **Note**: If asked to create an **Artifact Registry** repository, say **Yes (y)**. This is required to store the container image.
    *   *Replace `[YOUR_KEY_HERE]` with your actual key.*
    
3.  **Limitations**:
    -   **Storage**: Notes will vanish on restart unless you connect a **Cloud SQL** instance or mount a volume.
    -   **Reminders**: Sync works via the iPad Shortcut (Client-Side), so it **will** work!
    -   **Voice**: Ensure you access the Cloud Run URL via **HTTPS** (default) for the mic to work.
