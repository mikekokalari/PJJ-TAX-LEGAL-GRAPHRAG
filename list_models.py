import google.generativeai as genai

MY_KEY = "AIzaSyBAM--Kx2jgESPbYFfSTYEOw9tc-2aQyDE"
genai.configure(api_key=MY_KEY)

print("--- 📋 AVAILABLE MODELS ---")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"Error: {e}")
