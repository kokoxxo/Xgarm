"""Create a private Xgarm build configuration from GitHub Actions secrets."""

import argparse
import json
import os
from pathlib import Path
import re
import sys


def build_configuration(environment):
    api_id = environment.get('TELEGRAM_API_ID', '').strip()
    api_hash = environment.get('TELEGRAM_API_HASH', '').strip()
    bundle_id = environment.get('XGARM_BUNDLE_ID', '').strip() or 'com.xgarm.messenger'

    if not api_id or not api_hash:
        raise ValueError(
            'Add TELEGRAM_API_ID and TELEGRAM_API_HASH in repository Settings > '
            'Secrets and variables > Actions. Get your own API credentials at https://my.telegram.org/apps.'
        )
    if not re.fullmatch(r'[1-9][0-9]*', api_id) or int(api_id) > 2147483647:
        raise ValueError('TELEGRAM_API_ID must be a positive 32-bit integer.')
    if not re.fullmatch(r'[a-fA-F0-9]{32}', api_hash):
        raise ValueError('TELEGRAM_API_HASH must contain 32 hexadecimal characters.')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z0-9-]+)+', bundle_id):
        raise ValueError('XGARM_BUNDLE_ID must be a valid reverse-DNS bundle identifier.')

    return {
        'bundle_id': bundle_id,
        'api_id': api_id,
        'api_hash': api_hash,
        # This archive has no Apple identity. The installation tool must sign with its own team.
        'team_id': 'XGARM00000',
        'is_internal_build': 'false',
        'is_appstore_build': 'false',
        'appstore_id': '0',
        'app_specific_url_scheme': 'xgarm',
        'premium_iap_product_id': '',
        'enable_siri': False,
        'enable_icloud': False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    destination = parser.add_mutually_exclusive_group(required=True)
    destination.add_argument('--output', type=Path)
    destination.add_argument('--validate-only', action='store_true')
    arguments = parser.parse_args()
    try:
        configuration = build_configuration(os.environ)
    except ValueError as error:
        print('Xgarm configuration error: {}'.format(error), file=sys.stderr)
        return 1

    if arguments.output is not None:
        arguments.output.parent.mkdir(parents=True, exist_ok=True)
        with os.fdopen(os.open(arguments.output, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w') as output:
            json.dump(configuration, output, indent=2)
            output.write('\n')
    print('Xgarm API configuration is valid.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
