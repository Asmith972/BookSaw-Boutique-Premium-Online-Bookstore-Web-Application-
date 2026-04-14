import os
from google import genai
from dotenv import load_dotenv

API_KEY = "AIzaSyCkcZcIoeM3ephRgN8tg_kOOJ6FyWBa_6k" 
client = genai.Client(api_key=API_KEY)

def test():
    try:
        print("Testing each model for valid content generation...")
        models = [m.name for m in client.models.list()]
        for model_name in models:
            # Skip non-generative models
            if "embedding" in model_name or "aqa" in model_name or "imagen" in model_name or "veo" in model_name:
                continue
            
            try:
                print(f"Trying {model_name}...")
                response = client.models.generate_content(
                    model=model_name,
                    contents="Hi"
                )
                print(f"SUCCESS with {model_name}!")
                print(f"Response: {response.text}")
                return
            except Exception as e:
                print(f"FAILED {model_name}: {str(e)}")
    except Exception as e:
        print("General failure:", str(e))

if __name__ == "__main__":
    test()
