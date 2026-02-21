import google.generativeai as genai
import json

with open("../secrets.json", "r") as f:
    api_key = json.load(f)["GEMINI_API_KEY"]

genai.configure(api_key=api_key)

print("Available Models:")
for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
