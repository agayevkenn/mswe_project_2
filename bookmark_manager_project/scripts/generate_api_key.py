import argparse
import json
import secrets


parser = argparse.ArgumentParser()
parser.add_argument("--user", required=True)
args = parser.parse_args()
api_key = secrets.token_urlsafe(32)
configuration = json.dumps({api_key: args.user})
print(f"export API_KEYS_JSON='{configuration}'")
print("Save this value in your local environment. Do not commit it to Git.")
