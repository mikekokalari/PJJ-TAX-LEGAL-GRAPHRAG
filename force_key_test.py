import google.generativeai as genai
import os

print("--- 🔑 HARDCODED KEY TEST ---")

MY_KEY = "AIzaSyBAM--Kx2jgESPbYFfSTYEOw9tc-2aQyDE"

def try_model(model_name):
    print(f"⏳ Testing {model_name}...")
    try:
        genai.configure(api_key=MY_KEY)
        model = genai.GenerativeModel(model_name)
        response = model.generate_content("Hello! Are you working?")
        print(f"✅ SUCCESS with {model_name}: {response.text[:50]}...")
        return True
    except Exception as e:
        print(f"❌ ERROR with {model_name}: {e}")
        return False

models_to_try = [
    'gemini-1.5-flash',
    'models/gemini-1.5-flash',
    'gemini-flash-latest',
    'models/gemini-flash-latest',
    'gemini-2.0-flash'
]

for m in models_to_try:
    if try_model(m):
        break