from passlib.context import CryptContext

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12
)


class Hash:

    @staticmethod
    def bcrypt(password: str) -> str:
        """Hash plain password"""

        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password exceeds bcrypt maximum length of 72 bytes")

        return pwd_context.hash(password)

    @staticmethod
    def verify(plain_password: str, hashed_password: str) -> bool:
        """Verify password"""

        return pwd_context.verify(plain_password, hashed_password)