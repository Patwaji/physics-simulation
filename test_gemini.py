"""
Test script to verify Gemini API setup
"""

import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

api_key = os.getenv('GEMINI_API_KEY')

if not api_key or api_key == 'your_api_key_here':
    print("❌ No API key found!")
    print("\nTo set up your API key:")
    print("1. Open .env file")
    print("2. Replace 'your_api_key_here' with your actual Gemini API key")
    print("3. Get your key from: https://makersuite.google.com/app/apikey")
else:
    print("✓ API key found!")
    print(f"✓ Key starts with: {api_key[:10]}...")
    
    # Try to import and test Gemini
    try:
        from src.llm_parser import GeminiParser
        parser = GeminiParser(api_key=api_key)
        
        if parser.enabled:
            print("✓ Gemini parser initialized successfully!")
            print("\nTesting with a simple prompt...")
            
            result = parser.parse("a red ball")
            print(f"✓ Parse test successful!")
            print(f"  - Objects: {len(result['objects'])}")
            print(f"  - Friction: {result.get('friction_enabled', False)}")
        else:
            print("❌ Gemini parser not enabled")
    except Exception as e:
        print(f"❌ Error testing parser: {e}")

print("\nReady to run the simulation!")
