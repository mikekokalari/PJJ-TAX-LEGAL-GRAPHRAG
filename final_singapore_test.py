import vertexai
from vertexai.generative_models import GenerativeModel
import google.auth

print("--- 🌏 SINGAPORE CONNECTIVITY TEST ---")

PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "asia-southeast1"
MODEL_ID = "gemini-2.0-flash-lite-001"

try:
    # 1. Force a credential refresh within Python
    credentials, project = google.auth.default(quota_project_id=PROJECT_ID)
    print(f"✅ Credentials found for project: {project}")

    # 2. Initialize Vertex AI
    vertexai.init(project=PROJECT_ID, location=LOCATION, credentials=credentials)
    print(f"✅ Vertex AI initialized in {LOCATION}")

    # 3. Load Model
    model = GenerativeModel(MODEL_ID)
    
    # 4. Generate
    print(f"⏳ Sending request to {MODEL_ID}...")
    response = model.generate_content("Ping. Reply 'PONG' if you hear me.")
    print(f"🚀 SUCCESS! Response: {response.text}")

except Exception as e:
    print(f"❌ ERROR: {e}")