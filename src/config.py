import os
import json
from pathlib import Path

def get_auth_token():
    """
    Get authentication token from multiple sources in order of preference:
    1. Environment variable DOSS_AUTH_TOKEN
    2. Config file (.env or config.json)
    3. Prompt user if not found
    """

    # Try environment variable first
    token = os.environ.get('DOSS_AUTH_TOKEN')
    if token:
        return token

    # Try .env file
    env_file = Path('.env')
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                if line.startswith('DOSS_AUTH_TOKEN='):
                    token = line.split('=', 1)[1].strip().strip('"\'')
                    if token:
                        return token

    # Try config.json
    config_file = Path('config.json')
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                token = config.get('DOSS_AUTH_TOKEN')
                if token:
                    return token
        except json.JSONDecodeError:
            pass

    # If no token found, provide instructions
    print("\n" + "="*60)
    print("AUTHENTICATION TOKEN REQUIRED")
    print("="*60)
    print("\nNo authentication token found. Please provide it using one of these methods:\n")
    print("1. Set environment variable:")
    print("   export DOSS_AUTH_TOKEN='your_token_here'\n")
    print("2. Create a .env file with:")
    print("   DOSS_AUTH_TOKEN=your_token_here\n")
    print("3. Create a config.json file with:")
    print('   {"DOSS_AUTH_TOKEN": "your_token_here"}\n')
    print("To get a token:")
    print("1. Open admin.doss.com and log in")
    print("2. Open browser developer tools (F12)")
    print("3. Go to Network tab")
    print("4. Click on any organization")
    print("5. Find any GraphQL request")
    print("6. Copy the token from Authorization header (after 'Bearer ')")
    print("\nNote: Tokens expire every ~15 minutes")
    print("="*60 + "\n")

    return None

# API Configuration
API_URL = "https://api-admin.doss.com/graphql"
# Alternative endpoint for some mutations
ADMIN_API_URL = "https://admin.doss.com/graphql"
DEFAULT_HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}

def get_headers(auth_token=None):
    """Get headers with authentication token"""
    if not auth_token:
        auth_token = get_auth_token()

    if not auth_token:
        return None

    headers = DEFAULT_HEADERS.copy()
    headers["Authorization"] = f"Bearer {auth_token}"
    return headers