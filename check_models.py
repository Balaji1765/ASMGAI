import os
from dotenv import load_dotenv          # <— add this
import google.generativeai as genai      # <— correct import

# load .env from current folder
load_dotenv()

# now GOOGLE_API_KEY will be available
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise RuntimeError("GOOGLE_API_KEY not found in environment variables or .env file")

genai.configure(api_key=api_key)

# list all available Gemini models
for m in genai.list_models():
    print(m.name)
