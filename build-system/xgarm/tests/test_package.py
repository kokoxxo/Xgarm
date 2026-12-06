import importlib.util
from pathlib import Path
import plistlib
import struct
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[1] / 'package.py'
spec = importlib.util.spec_from_file_location('xgarm_package', SCRIPT)
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)


class PackageVerificationTests(unittest.TestCase):
    def write_fixture(self, path, platform='iPhoneOS', bundle_id='com.xgarm.messenger', cpu=0x0100000C):
        info = {
            'CFBundleDisplayName': 'Xgarm',
            'CFBundleIdentifier': bundle_id,
            'CFBundleSupportedPlatforms': [platform],
            'CFBundleExecutable': 'Telegram',
        }
        with zipfile.ZipFile(path, 'w') as archive:
            archive.writestr('Payload/Telegram.app/Info.plist', plistlib.dumps(info))
            archive.writestr('Payload/Telegram.app/Telegram', struct.pack('<III', 0xFEEDFACF, cpu, 0))

    def test_arm64_device_metadata_is_accepted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.zip'
            self.write_fixture(path)
            self.assertEqual(package.verify_ipa(path, 'com.xgarm.messenger')['CFBundleDisplayName'], 'Xgarm')

    def test_arm64_simulator_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.zip'
            self.write_fixture(path, platform='iPhoneSimulator')
            with self.assertRaisesRegex(ValueError, 'device build'):
                package.verify_ipa(path, 'com.xgarm.messenger')

    def test_unexpected_bundle_identifier_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.zip'
            self.write_fixture(path, bundle_id='com.example.other')
            with self.assertRaisesRegex(ValueError, 'bundle identifier'):
                package.verify_ipa(path, 'com.xgarm.messenger')

    def test_wrong_executable_architecture_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'fixture.zip'
            self.write_fixture(path, cpu=0x01000007)
            with self.assertRaisesRegex(ValueError, 'ARM Mach-O'):
                package.verify_ipa(path, 'com.xgarm.messenger')


if __name__ == '__main__':
    unittest.main()
