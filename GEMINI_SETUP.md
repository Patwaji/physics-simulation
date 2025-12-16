# Setting Up Gemini API Key

This project uses Google Gemini for intelligent natural language parsing of physics scenarios.

## Getting Your API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

## Setting Up the API Key

1. Copy the `.env.example` file to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Open `.env` in a text editor and replace `your_api_key_here` with your actual API key:
   ```
   GEMINI_API_KEY=AIzaSy...your_actual_key_here
   ```

3. Save the file

## Security Notes

- **NEVER** commit your `.env` file to git (it's already in `.gitignore`)
- **NEVER** share your API key publicly
- Keep your `.env` file secure and local to your machine

## Fallback Behavior

If no API key is provided, the application will automatically fall back to the regex-based parser. The LLM parser provides much better understanding of natural language, but the regex parser still works for most common scenarios.

## Benefits of Using Gemini

- **Better understanding**: Handles variations like "toss a ball" vs "throw a sphere"
- **Unit conversion**: Automatically converts km/h, mph, feet, etc.
- **Context awareness**: Understands "no friction" vs "with friction"
- **Complex scenarios**: Can parse multi-step physics problems
- **Natural language**: More forgiving of typos and natural phrasing
