import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'configure.py'
spec = importlib.util.spec_from_file_location('xgarm_configure', SCRIPT)
configure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(configure)


class ConfigurationTests(unittest.TestCase):
    def valid_environment(self):
        return {'TELEGRAM_API_ID': '12345', 'TELEGRAM_API_HASH': '0123456789abcdef' * 2}

    def test_missing_credentials_stop_before_a_build(self):
        with self.assertRaisesRegex(ValueError, 'Secrets and variables'):
            configure.build_configuration({})

    def test_invalid_credentials_do_not_appear_in_errors(self):
        environment = self.valid_environment()
        environment['TELEGRAM_API_HASH'] = 'private-invalid-api-hash'
        with self.assertRaises(ValueError) as result:
            configure.build_configuration(environment)
        self.assertNotIn(environment['TELEGRAM_API_HASH'], str(result.exception))

    def test_bundle_id_cannot_inject_bazel_configuration(self):
        environment = self.valid_environment()
        environment['XGARM_BUNDLE_ID'] = 'com.example.app"\nunsafe'
        with self.assertRaisesRegex(ValueError, 'bundle identifier'):
            configure.build_configuration(environment)

    def test_private_configuration_is_written_without_printing_credentials(self):
        environment = os.environ.copy()
        environment.update(self.valid_environment())
        environment.pop('XGARM_BUNDLE_ID', None)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'config.json'
            result = subprocess.run([sys.executable, str(SCRIPT), '--output', str(output)],
                                    env=environment, capture_output=True, text=True, check=True)
            configuration = json.loads(output.read_text())
        self.assertEqual(configuration['bundle_id'], 'com.xgarm.messenger')
        self.assertEqual(configuration['api_hash'], environment['TELEGRAM_API_HASH'])
        self.assertNotIn(environment['TELEGRAM_API_HASH'], result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
