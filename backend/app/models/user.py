from sqlmodel import Field, SQLModel


class User(SQLModel, table=True):
    __tablename__ = "users"

    id: int | None = Field(default=None, primary_key=True)
    full_name: str = Field(min_length=1, max_length=150)
    email: str = Field(index=True, unique=True, max_length=255)
    phone: str = Field(max_length=32)
    hashed_password: str
    role: str = Field(default="customer", max_length=32, index=True)
    is_blacklisted: bool = Field(default=False)
    cnic_number: str | None = Field(default=None, index=True, max_length=15)
