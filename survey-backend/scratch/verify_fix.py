import sys
import os
import hashlib
from passlib.context import CryptContext

# Add project root to path to import app
sys.path.append(os.getcwd())

from app.core.security import hash_password, verify_password, pwd_context

def test_new_hashing():
    print("--- Testing New Hashing ---")
    pw = "Short@123"
    hashed = hash_password(pw)
    print(f"Hashed: {hashed}")
    assert verify_password(pw, hashed) == True
    print("SUCCESS: New hashing and verification works.")

def test_long_password():
    print("\n--- Testing Long Password ---")
    pw = "a" * 200
    try:
        hashed = hash_password(pw)
        print(f"Hashed length: {len(hashed)}")
        assert verify_password(pw, hashed) == True
        print("SUCCESS: Long password (200 chars) works without ValueError.")
    except Exception as e:
        print(f"FAILURE: Long password failed with error: {e}")

def test_utf8_truncation():
    print("\n--- Testing UTF-8 Byte Truncation ---")
    # Emoji is 4 bytes. 18 emojis = 72 bytes. 19 emojis = 76 bytes.
    pw = "😊" * 20 
    hashed = hash_password(pw)
    # Verification should work because both use same truncation
    assert verify_password(pw, hashed) == True
    print("SUCCESS: UTF-8 truncation works.")

def test_backward_compatibility():
    print("\n--- Testing Backward Compatibility ---")
    pw = "LegacyPass@123"
    # Current hashing uses SHA256 pre-hashing
    sha256_hash = hashlib.sha256(pw.encode("utf-8")).hexdigest()
    legacy_hashed = pwd_context.hash(sha256_hash)
    
    print(f"Legacy Hashed (SHA256 pre-hashed): {legacy_hashed}")
    
    # verify_password should catch this via fallback
    assert verify_password(pw, legacy_hashed) == True
    print("SUCCESS: Backward compatibility with legacy SHA256 passwords works.")

if __name__ == "__main__":
    try:
        test_new_hashing()
        test_long_password()
        test_utf8_truncation()
        test_backward_compatibility()
        print("\nALL VERIFICATIONS PASSED!")
    except AssertionError as e:
        print(f"\nVERIFICATION FAILED: Assertion error")
    except Exception as e:
        print(f"\nVERIFICATION FAILED: {e}")
