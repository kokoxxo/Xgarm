"""Verify a device IPA before exposing it as a downloadable Xgarm artifact."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import shutil
import struct
import zipfile


def verify_ipa(ipa_path, bundle_id):
    with zipfile.ZipFile(ipa_path) as archive:
        with archive.open('Payload/Telegram.app/Info.plist') as source:
            info = plistlib.load(source)
        if info.get('CFBundleDisplayName') != 'Xgarm':
            raise ValueError('The IPA does not have the Xgarm display name.')
        if info.get('CFBundleIdentifier') != bundle_id:
            raise ValueError('The IPA has an unexpected bundle identifier.')
        if info.get('CFBundleSupportedPlatforms') != ['iPhoneOS']:
            raise ValueError('The IPA is not an iPhone device build.')
        binary_path = 'Payload/Telegram.app/{}'.format(info['CFBundleExecutable'])
        with archive.open(binary_path) as executable:
            header = executable.read(12)
        if len(header) != 12:
            raise ValueError('The IPA has no valid executable header.')
        magic, cpu_type, _ = struct.unpack('<III', header)
        if magic != 0xFEEDFACF or cpu_type != 0x0100000C:
            raise ValueError('The IPA executable is not a 64-bit ARM Mach-O binary.')
        if archive.testzip() is not None:
            raise ValueError('The IPA contains a corrupt ZIP entry.')
    return info


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--artifacts', type=Path, required=True)
    arguments = parser.parse_args()
    source = arguments.artifacts / 'Telegram.ipa'
    bundle_id = os.environ.get('XGARM_BUNDLE_ID', '').strip() or 'com.xgarm.messenger'
    info = verify_ipa(source, bundle_id)
    destination = arguments.artifacts / 'Xgarm-unsigned.ipa'
    shutil.move(source, destination)
    with destination.open('rb') as ipa_file:
        digest = hashlib.file_digest(ipa_file, 'sha256').hexdigest()
    destination.with_suffix('.ipa.sha256').write_text('{}  {}\n'.format(digest, destination.name), encoding='utf-8')
    manifest = {
        'name': 'Xgarm',
        'version': info['CFBundleShortVersionString'],
        'build': info['CFBundleVersion'],
        'bundle_id': bundle_id,
        'source_commit': os.environ.get('GITHUB_SHA', ''),
        'workflow_run': os.environ.get('GITHUB_RUN_ID', ''),
        'signing': 'unsigned; sign before installation',
        'sha256': digest,
    }
    (arguments.artifacts / 'Xgarm-build.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    summary_path = os.environ.get('GITHUB_STEP_SUMMARY')
    if summary_path:
        with open(summary_path, 'a', encoding='utf-8') as summary:
            summary.write('Xgarm {} ({}) compiled successfully. Download the IPA from this run\'s Artifacts. '
                          'The IPA must be signed before installation.\n'.format(manifest['version'], manifest['build']))


if __name__ == '__main__':
    main()
