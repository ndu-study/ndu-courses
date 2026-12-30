#!/usr/bin/env python3
"""Set, change or remove the site's access code («الرقم السري»).

    python3 tools/gate/set-code.py            # asks for the code (it is not shown), then writes GATE in js/config.js
    python3 tools/gate/set-code.py --remove   # takes GATE out: the site opens without a code

Only a salted, slowed digest of the code is written. The repository is public, so never write the code itself in a
file, a commit message or a picture. Latin letters and digits only; capitals and small letters count as the same.
Every device is asked for the new code once, within 10 minutes of publishing (the browser keeps js/config.js that long).
"""
import getpass, hashlib, os, re, secrets, sys

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'js', 'config.js')
ROUNDS = 300000


def main():
    text = open(PATH, encoding='utf-8').read()
    text = re.sub(r",?\n  GATE: \{[^}]*\}", '', text)
    if '--remove' not in sys.argv[1:]:
        code = getpass.getpass('Code: ') if sys.stdin.isatty() else sys.stdin.readline()
        code = re.sub(r'\s', '', code).lower()  # as plainCode() in js/app.js
        if not re.fullmatch(r'[a-z0-9]{4,}', code):
            sys.exit('The code needs 4 or more Latin letters and digits. Nothing was changed.')
        salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac('sha256', code.encode(), salt.encode(), ROUNDS).hex()
        text = re.sub(r"\n\};\s*$", lambda m: ",\n  GATE: { salt: '%s', n: %d, hash: '%s' }\n};\n" % (salt, ROUNDS, digest), text)
        if 'GATE:' not in text:
            sys.exit('js/config.js does not look as expected. Nothing was changed.')
    open(PATH, 'w', encoding='utf-8').write(text)
    print('js/config.js: ' + ('the code is set.' if 'GATE:' in text else 'no code is asked for.'))


main()
