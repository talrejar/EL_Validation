#!/usr/bin/env python3
"""Direct test of environment loading"""
import os
from dotenv import load_dotenv

print("Before loading .env:")
print(f"OPENAI_API_KEY: {os.getenv('OPENAI_API_KEY', 'Not set')}")
print(f"ELEVENLABS_API_KEY: {os.getenv('ELEVENLABS_API_KEY', 'Not set')}")

# Force load .env file
print("\nLoading .env file...")
load_dotenv(override=True)

print("\nAfter loading .env:")
openai_key = os.getenv('OPENAI_API_KEY', 'Not set')
elevenlabs_key = os.getenv('ELEVENLABS_API_KEY', 'Not set')

print(f"OPENAI_API_KEY: {openai_key[:15]}... (length: {len(openai_key)})" if openai_key != 'Not set' else "OPENAI_API_KEY: Not set")
print(f"ELEVENLABS_API_KEY: {elevenlabs_key[:15]}... (length: {len(elevenlabs_key)})" if elevenlabs_key != 'Not set' else "ELEVENLABS_API_KEY: Not set")

# Test if they start with the expected prefixes
if openai_key.startswith('sk-proj-'):
    print("✅ OpenAI API key format looks correct")
elif openai_key.startswith('sk-'):
    print("✅ OpenAI API key starts with sk- (older format)")
else:
    print(f"❌ OpenAI API key format unexpected: {openai_key[:20]}...")

if elevenlabs_key.startswith('sk_'):
    print("✅ ElevenLabs API key format looks correct")
else:
    print(f"❌ ElevenLabs API key format unexpected: {elevenlabs_key[:20]}...")
