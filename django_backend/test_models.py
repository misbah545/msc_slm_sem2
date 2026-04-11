import os
import unittest


class GeminiModelsTests(unittest.TestCase):
    @unittest.skipUnless(
        os.getenv('RUN_EXTERNAL_TESTS') == '1' and os.getenv('GOOGLE_API_KEY'),
        'External test skipped (set RUN_EXTERNAL_TESTS=1 and GOOGLE_API_KEY).',
    )
    def test_can_list_models(self):
        from google import genai

        client = genai.Client(api_key=os.environ['GOOGLE_API_KEY'])
        models = list(client.models.list())
        self.assertGreater(len(models), 0)
