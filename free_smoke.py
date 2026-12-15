"""One free OpenRouter request; no Metaculus access or publishing."""
import json
import math
import os
import re
import urllib.request

URL = 'https://openrouter.ai/api/v1/chat/completions'
MODEL = 'openrouter/free'

def request_payload():
    return {'model': MODEL, 'messages': [{'role': 'user', 'content': 'A fair six-sided die is rolled once. What is the probability of a six? Return only a decimal between 0 and 1.'}], 'max_tokens': 256, 'temperature': 0, 'provider': {'max_price': {'prompt': 0, 'completion': 0, 'request': 0}}}

def validate_response(data):
    cost = data.get('usage', {}).get('cost')
    if cost is None or isinstance(cost, bool) or not math.isfinite(float(cost)) or float(cost) != 0:
        raise ValueError('Zero cost not confirmed; stop.')
    content = data['choices'][0]['message']['content'].strip()
    if not re.fullmatch(r'(?:0(?:\.\d+)?|1(?:\.0+)?)', content):
        raise ValueError('Invalid probability format.')
    p = float(content)
    if abs(p - 1/6) > 0.02:
        raise ValueError('Probability smoke check failed.')
    return p

def main():
    key = os.environ.get('OPENROUTER_API_KEY')
    if not key:
        raise SystemExit('OPENROUTER_API_KEY is missing.')
    req = urllib.request.Request(URL, data=json.dumps(request_payload()).encode(), headers={'Authorization': 'Bearer '+key, 'Content-Type':'application/json'}, method='POST')
    # No retry or paid fallback. Do not print response bodies or credentials on failure.
    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            p = validate_response(json.load(response))
    except Exception:
        raise SystemExit('Free API smoke test failed; no retry. Check model availability and account settings.') from None
    print(f'Free model smoke test passed: probability={p:.4f}; reported cost $0; nothing published.')

if __name__ == '__main__':
    main()
