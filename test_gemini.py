# test_gemini.py
from dotenv import load_dotenv # Import to load from .env file
import os                      # Import to access environment variables
import google.generativeai as genai # Import the Gemini library

# Load environment variables from .env file
load_dotenv()

# Get your Gemini API key from the environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Check if the API key was loaded
if not GEMINI_API_KEY:
    print("Error: GEMINI_API_KEY not found in .env file.")
    print("Please make sure you have created a .env file in the same directory")
    print("as this script, and it contains GEMINI_API_KEY='YOUR_KEY_HERE'.")
else:
    # Configure the Gemini API with your key
    genai.configure(api_key=GEMINI_API_KEY)

    # Choose a Gemini model. 'gemini-1.5-flash' is good for quick responses.
    model = genai.GenerativeModel('gemini-1.5-flash')

    print("Attempting to get a response from Gemini...")
    try:
        # Send a simple message to Gemini
        response = model.generate_content("Hello, Gemini! What's your purpose?")
        # Print Gemini's response
        print("\nGemini's response:")
        print(response.text)
    except Exception as e:
        print(f"\nAn error occurred while talking to Gemini: {e}")
        print("Possible reasons: Incorrect API Key, network issue, or rate limit.")

