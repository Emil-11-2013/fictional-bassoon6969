from config import HF_API_KEY
import requests 
from PIL import Image
import io
import os
from colorama import init, Fore, Style
import json

init(autoreset=True)
def query_huggingface_api(api_url, payload=None, method="post", files=None):
    try:
        headers = {"Authorization": f"Bearer {HF_API_KEY}"}
        if method.lower() == "post":
            response = requests.post(api_url, headers=headers, json=payload, files=files)
        else:
            response = requests.get(api_url, headers=headers, params=payload)
        if response.status_code != 200:
            print(Fore.RED + f"Error: Received status code {response.status_code}")
            return None
        return response.content
    except Exception as e:
        print(Fore.RED + f"API request error: {e}")
        return None
    
def get_basic_caption(image, model="nlpconnect/vit-gpt2-image-captioning"):
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    buffered = io.BytesIO()
    image.save(buffered, format="JPEG")
    buffered.seek(0)
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    response = requests.post(api_url, headers=headers, files={"file": buffered})
    result = response.json()
    if isinstance(result, dict) and "error" in result:
        print(Fore.RED + f"API Error: {result['error']}")
        caption = result[0].get("generated_text", "No caption found.")
        return caption

def generate_text(prompt, model="gpt2", max_new_tokens=60):
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": max_new_tokens}}
    text_bytes = query_huggingface_api(api_url, payload)
    try:
        result = json.loads(text_bytes.decode("utf-8"))
    except Exception as e:
        raise Exception(f"Error decoding JSON response: {e}")
    if isinstance(result, dict) and "error" in result:
        raise Exception(result["error"])
    generated = result[0].get("generated_text", "")
    return generated

def truncate_text(text, word_limit):
   words = text.strip().split()
   return " ".join(words[word_limit])

def print_menu():
    os.system('cls' if os.name == 'nt' else 'clear')
    print(Fore.GREEN + Style.BRIGHT + "=== Hugging Face API Client ===")
    print(Fore.YELLOW + "1. Generate Caption for Image")
    print(Fore.YELLOW + "2. Generate Text from Prompt")
    print(Fore.YELLOW + "3. Exit")
    print(Fore.GREEN + "===============================")

def main():
    image_path = input("Enter the path to the image file: ")
    if not os.path.isfile(image_path):
        print(Fore.RED + "Invalid file path. Please try again.")
        return
    try:
        image = Image.open(image_path)
    except Exception as e:
        print(Fore.RED + f"Error opening image: {e}")
        return

    caption = get_basic_caption(image)
    print(Fore.CYAN + f"Generated Caption: {caption}")
    print(f"{Fore.YELLOW}????? basic caption:[style.BRIGHT]{caption}\n")

    while True:
        print_menu()
        choice = input("Select an option (1-3): ")
        if choice == "1":
            caption = get_basic_caption(image)
            print(Fore.CYAN + f"Generated Caption: {caption}")
        elif choice == "2":
            prompt = input("Enter your text prompt: ")
            try:
                generated_text = generate_text(prompt)
                truncated_text = truncate_text(generated_text, max_length=200)
                print(Fore.CYAN + f"Generated Text: {truncated_text}")
            except Exception as e:
                print(Fore.RED + f"Error generating text: {e}")
        elif choice == "3":
            print(Fore.GREEN + "Exiting the program. Goodbye!")
            break
        else:
            print(Fore.RED + "Invalid choice. Please select a valid option.")

if __name__ == "__main__":
 main()

    