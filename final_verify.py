import vertexai
from vertexai.generative_models import GenerativeModel

print("--- 🌏 FINAL CONNECTIVITY CHECK (US) ---")

# Hardcoded Configuration
PROJECT_ID = "gen-lang-client-0209516002"
LOCATION = "us-central1"
MODEL_ID = "projects/gen-lang-client-0209516002/locations/us-central1/publishers/google/models/gemini-1.5-flash-001"

try:
    # Initialize
    vertexai.init(project=PROJECT_ID, location=LOCATION)
    print(f"✅ Vertex AI Initialized for {LOCATION}")
    
    # Load Model
    model = GenerativeModel(MODEL_ID)
    print(f"✅ Model loaded: {MODEL_ID}")
    
    # Generate
    print("⏳ Sending test request...")
    response = model.generate_content("Reply with 'SYSTEM OPERATIONAL'")
    
    print("-" * 30)
    print(f"🚀 SUCCESS: {response.text}")
    print("-" * 30)

except Exception as e:
    print(f"❌ FAILURE: {e}")