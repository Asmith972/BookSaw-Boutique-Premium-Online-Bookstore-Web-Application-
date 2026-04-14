import os
from google import genai
from dotenv import load_dotenv

API_KEY = "AIzaSyA1uMoSxdsI_S6bklvKtNZ0QY7iqzbUhqA" 
client = genai.Client(api_key=API_KEY)

def test():
    try:
        print("Listing all available models for this NEW key...")
        for model in client.models.list():
            print(f"- {model.name}")
    except Exception as e:
        print("Failed to list models:", str(e))

if __name__ == "__main__":
    test()
