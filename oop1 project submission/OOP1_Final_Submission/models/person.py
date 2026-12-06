"""Domain people: inheritance and encapsulation demonstration."""
from abc import ABC, abstractmethod

class Person(ABC):
    def __init__(self, full_name: str, email: str):
        self.full_name = full_name.strip()
        self.email = email.strip().lower()
        self._password_hash = None

    @property
    def password_hash(self):
        return self._password_hash

    def set_password_hash(self, value: str):
        if not value:
            raise ValueError("Password hash cannot be empty.")
        self._password_hash = value

    @abstractmethod
    def get_profile_type(self) -> str:
        raise NotImplementedError

class Student(Person):
    def __init__(self, full_name: str, email: str):
        super().__init__(full_name, email)

    def get_profile_type(self) -> str:
        return "Student"

class Lecturer(Person):
    def get_profile_type(self) -> str:

        return "Lecturer"

class Admin(Person):
    def get_profile_type(self) -> str:
        return "Admin"
