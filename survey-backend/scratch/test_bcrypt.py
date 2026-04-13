from passlib.context import CryptContext
import hashlib

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)

def test_hashing():
    # Test short password
    pw = "Test@12345"
    sha256_hash = hashlib.sha256(pw.encode("utf-8")).hexdigest()
    print(f"Password: {pw}")
    print(f"SHA256 length: {len(sha256_hash)}")
    try:
        hashed = pwd_context.hash(sha256_hash)
        print("Success hashing SHA256 string")
        print(f"Hashed length: {len(hashed)}")
        verified = pwd_context.verify(sha256_hash, hashed)
        print(f"Verified: {verified}")
    except Exception as e:
        print(f"Error hashing SHA256 string: {e}")

    # Test long password direct
    long_pw = "a" * 100
    print(f"Long password length: {len(long_pw)}")
    try:
        hashed = pwd_context.hash(long_pw)
        print("Success hashing long password directly")
    except Exception as e:
        print(f"Error hashing long password directly: {e}")

if __name__ == "__main__":
    test_hashing()
