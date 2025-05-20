from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import threading
import unittest
from unittest.mock import patch
from promptbench.providers import generate
from promptbench.runner import evaluate


class ProviderProtocolTests(unittest.TestCase):
    def setUp(self):
        self.requests = []
        requests = self.requests

        class Receiver(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                requests.append((self.path, body))
                if body['model'] == 'invalid-response':
                    response = {'choices': []}
                elif self.path == '/api/generate':
                    response = {'response': 'answer'}
                elif self.path == '/v1/chat/completions':
                    response = {'choices': [{'message': {'content': 'answer'}}]}
                else:
                    response = {'content': [{'type': 'text', 'text': 'answer'}]}
                raw = json.dumps(response).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Receiver)
        thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.url = 'http://127.0.0.1:' + str(self.server.server_port)

    def test_provider_request_formats_over_local_http(self):
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'local-fixture-key',
                                    'ANTHROPIC_API_KEY': 'local-fixture-key'}):
            for provider in ['ollama', 'openai', 'anthropic']:
                self.assertEqual(generate(provider, 'fixture-model', 'question', self.url), 'answer')
        self.assertEqual([path for path, body in self.requests],
                         ['/api/generate', '/v1/chat/completions', '/v1/messages'])
        self.assertFalse(self.requests[0][1]['stream'])
        self.assertEqual(self.requests[1][1]['messages'][0]['content'], 'question')

    def test_malformed_response_becomes_a_failed_case(self):
        cases = [{'id': 'one', 'prompt': 'question', 'expected': 'answer'}]
        with patch.dict(os.environ, {'OPENAI_API_KEY': 'local-fixture-key'}):
            report = evaluate(cases, lambda case: generate(
                'openai', 'invalid-response', case['prompt'], self.url))
        self.assertEqual(report['errors'], 1)
        self.assertEqual(report['results'][0]['error'], 'ValueError')

    def test_unknown_provider(self):
        with self.assertRaises(ValueError):
            generate('unknown', 'model', 'prompt', self.url)
