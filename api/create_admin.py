import getpass
import asyncio
import re
from core.security import hash_password
from database import AsyncSessionLocal
from sqlalchemy import select
from models import User
from config import settings

def validate_email(email: str) -> bool:
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_password(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Пароль должен быть минимум 8 символов"
    if password.isdigit():
        return False, "Пароль не может состоять только из цифр"
    if password.isalpha():
        return False, "Пароль не может состоять только из букв"
    return True, ""

async def create_owner():
    print("=== Creating owner for system ===\n")

    name = input("Name: ")
    secret_code = getpass.getpass("Enter the secretKey: ")
    if secret_code != settings.owner_secret_code:
        print("SecretKey is not correct. Try one more time\n")
        secret_key = getpass.getpass("Enter the secretKey: ")
        if secret_key != settings.owner_secret_code:
            print("SecretKey is not correct. Goodbye\n")
            return 
        
    while True:
        email = input("Email: ")
        if not validate_email(email):
            print("❌ Email is not valid\n")
            continue
        email_confirm = input("Confirm Email: ")
        if email != email_confirm:
            print("❌ You entered different emails\n")
            continue
        break

    while True:
        password = getpass.getpass("Enter new password: ")
        is_valid, error = validate_password(password=password)
        if not is_valid:
            print(f"❌ {error} — попробуй снова")
            continue
        password_confirm = getpass.getpass("Confirm the password: ")
        if password_confirm != password:
            print("You entered different passwords.\n Try again\n")
            continue
        break

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(User).where(User.role == "owner"))
        existing = result.scalar_one_or_none()
        if existing:
            print(f"!!! Owner is already exist: {existing.email}")
        result = await db.execute(select(User).where(User.email == email))
        existing_email = result.scalar_one_or_none()
        if existing_email:
            print("❌ This email is already in database")
            return
        
        new_owner = User(
            name = name,
            email = email,
            role = "owner",
            hashed_password = hash_password(password),
        )
        db.add(new_owner)
        await db.commit()
        await db.refresh(new_owner)
        print("\nNew owner successfuly created!")
        print(f"\nID: {new_owner.id}")
        print(f"\nName: {new_owner.name}")
        print(f"\nEmail: {new_owner.email}")
        print(f"\nCreated at: {new_owner.created_at}")

if __name__ == "__main__":
    asyncio.run(create_owner())