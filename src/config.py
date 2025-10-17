import os
import json
from pathlib import Path

def get_auth_token():
    """
    Get admin authentication token (for api-admin.doss.com) from multiple sources:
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
    print("ADMIN AUTHENTICATION TOKEN REQUIRED")
    print("="*60)
    print("\nNo admin authentication token found. Please provide it using one of these methods:\n")
    print("1. Set environment variable:")
    print("   export DOSS_AUTH_TOKEN='your_token_here'\n")
    print("2. Create a .env file with:")
    print("   DOSS_AUTH_TOKEN=your_token_here\n")
    print("3. Create a config.json file with:")
    print('   {"DOSS_AUTH_TOKEN": "your_token_here"}\n')
    print("To get an admin token:")
    print("1. Open admin.doss.com and log in")
    print("2. Open browser developer tools (F12)")
    print("3. Go to Network tab")
    print("4. Click on any organization")
    print("5. Find any GraphQL request to api-admin.doss.com")
    print("6. Copy the token from Authorization header (after 'Bearer ')")
    print("\nNote: Tokens expire every ~15 minutes")
    print("="*60 + "\n")

    return None

def get_app_token():
    """
    Get app authentication token (for api.doss.com) from multiple sources:
    1. Environment variable DOSS_APP_TOKEN
    2. Config file (.env or config.json)
    3. Fall back to DOSS_AUTH_TOKEN if DOSS_APP_TOKEN not found
    """

    # Try environment variable first
    token = os.environ.get('DOSS_APP_TOKEN')
    if token:
        return token

    # Try .env file
    env_file = Path('.env')
    if env_file.exists():
        with open(env_file, 'r') as f:
            for line in f:
                if line.startswith('DOSS_APP_TOKEN='):
                    token = line.split('=', 1)[1].strip().strip('"\'')
                    if token:
                        return token

    # Try config.json
    config_file = Path('config.json')
    if config_file.exists():
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                token = config.get('DOSS_APP_TOKEN')
                if token:
                    return token
        except json.JSONDecodeError:
            pass

    # Fall back to DOSS_AUTH_TOKEN for backward compatibility
    token = get_auth_token()
    if token:
        return token

    # If no token found, provide instructions
    print("\n" + "="*60)
    print("APP AUTHENTICATION TOKEN REQUIRED")
    print("="*60)
    print("\nNo app authentication token found. Please provide it using one of these methods:\n")
    print("1. Set environment variable:")
    print("   export DOSS_APP_TOKEN='your_token_here'\n")
    print("2. Create a .env file with:")
    print("   DOSS_APP_TOKEN=your_token_here\n")
    print("3. Create a config.json file with:")
    print('   {"DOSS_APP_TOKEN": "your_token_here"}\n')
    print("To get an app token:")
    print("1. Open app.doss.com and log in")
    print("2. Open browser developer tools (F12)")
    print("3. Go to Network tab")
    print("4. Perform any action in the app")
    print("5. Find any GraphQL request to api.doss.com")
    print("6. Copy the token from Authorization header (after 'Bearer ')")
    print("\nNote: App tokens are different from admin tokens")
    print("Note: Tokens expire every ~15 minutes")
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