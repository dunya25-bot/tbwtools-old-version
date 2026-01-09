from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Password you want to hash
plain_password = "user@123"

# Generate hash
hashed_password = pwd_context.hash(plain_password)

print(hashed_password)