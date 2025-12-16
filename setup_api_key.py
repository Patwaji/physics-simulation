"""
Simple script to set up your Gemini API key
"""

def setup_api_key():
    print("=" * 50)
    print("Gemini API Key Setup")
    print("=" * 50)
    print()
    print("Paste your Gemini API key below:")
    print("(Get it from: https://makersuite.google.com/app/apikey)")
    print()
    
    api_key = input("API Key: ").strip()
    
    if not api_key or api_key == "your_api_key_here":
        print("\nError: Please provide a valid API key")
        return
    
    # Write to .env file
    with open('.env', 'w') as f:
        f.write(f"# Environment variables for Physics Simulation Tool\n")
        f.write(f"# DO NOT commit this file to git!\n\n")
        f.write(f"# Google Gemini API Key\n")
        f.write(f"GEMINI_API_KEY={api_key}\n")
    
    print("\n✓ API key saved to .env file!")
    print("✓ You can now run the simulation with LLM-powered parsing")
    print("\nRun: python -m src.main")

if __name__ == "__main__":
    setup_api_key()
