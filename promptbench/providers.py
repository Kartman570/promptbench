import json
import os
from urllib.request import Request, urlopen


def generate(provider, model, prompt, base_url=None, timeout=60):
    headers = {'Content-Type': 'application/json'}
    if provider == 'ollama':
        url = (base_url or 'http://127.0.0.1:11434').rstrip('/') + '/api/generate'
        body = {'model': model, 'prompt': prompt, 'stream': False,
                'options': {'temperature': 0}}
    elif provider == 'openai':
        url = (base_url or 'https://api.openai.com').rstrip('/') + '/v1/chat/completions'
        headers['Authorization'] = 'Bearer ' + os.environ['OPENAI_API_KEY']
        body = {'model': model, 'messages': [{'role': 'user', 'content': prompt}],
                'temperature': 0}
    elif provider == 'anthropic':
        url = (base_url or 'https://api.anthropic.com').rstrip('/') + '/v1/messages'
        headers.update({'x-api-key': os.environ['ANTHROPIC_API_KEY'],
                        'anthropic-version': '2023-06-01'})
        body = {'model': model, 'max_tokens': 512,
                'messages': [{'role': 'user', 'content': prompt}]}
    else:
        raise ValueError('Unknown provider')
    request = Request(url, data=json.dumps(body).encode(), headers=headers, method='POST')
    with urlopen(request, timeout=timeout) as response:
        raw = response.read(4 * 1024 * 1024 + 1)
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError('Response is too large')
    data = json.loads(raw)
    try:
        if provider == 'ollama':
            answer = data['response']
        elif provider == 'openai':
            answer = data['choices'][0]['message']['content']
        else:
            answer = ''.join(part.get('text', '') for part in data['content']
                             if part.get('type') == 'text')
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError('Provider returned an invalid response shape') from error
    if not isinstance(answer, str):
        raise ValueError('Provider returned a non-text answer')
    return answer
