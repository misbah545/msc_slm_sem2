import os
import unittest


class GeminiSmokeTests(unittest.TestCase):
    @unittest.skipUnless(
        os.getenv('RUN_EXTERNAL_TESTS') == '1' and os.getenv('GOOGLE_API_KEY'),
        'External test skipped (set RUN_EXTERNAL_TESTS=1 and GOOGLE_API_KEY).',
    )
    def test_models_endpoint_reachable(self):
        from google import genai

        client = genai.Client(api_key=os.environ['GOOGLE_API_KEY'])
        _ = next(iter(client.models.list()))

