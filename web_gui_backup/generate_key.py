__author__ = 'mkv-aql'
import secrets

# Generate a 32-byte random secret key
print(secrets.token_hex(32))
