"""Field level encryption helpers.

Some case fields hold sensitive personal information, for example the support
request description and the internal staff notes. These are encrypted before
they are written to the database so that anyone who gains direct access to the
database file cannot read them in plain text.

Encryption uses Fernet from the cryptography library, which provides
authenticated symmetric encryption. The key is supplied through the
FIELD_ENCRYPTION_KEY environment variable.
"""

from cryptography.fernet import Fernet, InvalidToken


def generate_key():
    """Return a new Fernet key as a string.

    Run this once and store the result in your environment to set up
    FIELD_ENCRYPTION_KEY.
    """
    return Fernet.generate_key().decode("utf-8")


class FieldCipher:
    """Wraps a Fernet instance and tolerates empty or missing values."""

    def __init__(self, key):
        if not key:
            raise ValueError(
                "FIELD_ENCRYPTION_KEY is not set. Generate one with "
                "crypto_utils.generate_key() and add it to your environment."
            )
        if isinstance(key, str):
            key = key.encode("utf-8")
        self._fernet = Fernet(key)

    def encrypt(self, plaintext):
        if plaintext is None:
            return None
        if not isinstance(plaintext, str):
            plaintext = str(plaintext)
        token = self._fernet.encrypt(plaintext.encode("utf-8"))
        return token.decode("utf-8")

    def decrypt(self, token):
        if token is None:
            return None
        try:
            if isinstance(token, str):
                token = token.encode("utf-8")
            return self._fernet.decrypt(token).decode("utf-8")
        except InvalidToken:
            # Returned when the data is not valid or the key is wrong. We fail
            # closed rather than leaking a partial value.
            return "[unable to decrypt]"
