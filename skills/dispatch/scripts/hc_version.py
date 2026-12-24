"""The Herdr CLI version validated by Dispatch's live contract check."""

import subprocess


# Update only after running hc-contract.py against the new version.
TESTED_HC_VERSION = 'hc 0.1.23'


def hc_version():
    result = subprocess.run(['hc', '--version'], check=True, capture_output=True,
                            text=True, errors='replace', timeout=5)
    version = ' '.join(result.stdout.split())
    if not version:
        raise ValueError('empty hc version')
    return version
