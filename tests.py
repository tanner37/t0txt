import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from flask import Flask

with patch.object(Flask, 'run'):
    import t0txt as app_module

app_module.flask_app.config['TESTING'] = True


class T0TxtUpgradeTests(unittest.TestCase):
    def test_python_311_or_newer_runtime(self):
        self.assertGreaterEqual(sys.version_info[:2], (3, 11))

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        app_module.DB = str(Path(self.temp_dir.name) / 'notes')
        self.client = app_module.flask_app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_generated_ids_are_four_uppercase_letters(self):
        for _ in range(20):
            self.assertRegex(app_module.new_id(), r'^[A-Z]{4}$')

    def test_paste_create_and_read_round_trip(self):
        response = self.client.post('/', data={'txt': 'upgrade-safe note'})
        self.assertEqual(response.status_code, 200)
        note_url = response.get_data(as_text=True).strip()
        note_id = note_url.rsplit('/', 1)[1]
        fetched = self.client.get('/' + note_id)
        self.assertEqual(fetched.status_code, 200)
        self.assertEqual(fetched.get_data(as_text=True), 'upgrade-safe note\n')

    def test_empty_paste_is_rejected(self):
        self.assertEqual(self.client.post('/', data={'txt': ''}).status_code, 400)


if __name__ == '__main__':
    unittest.main()
