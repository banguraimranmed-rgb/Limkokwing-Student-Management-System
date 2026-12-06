"""RBAC user models. Each subtype implements get_permissions polymorphically."""
from abc import ABC, abstractmethod

class User(ABC):
    def __init__(self, user_id: int, full_name: str):
        self.user_id = user_id
        self.full_name = full_name

    @abstractmethod
    def get_permissions(self) -> set[str]:
        raise NotImplementedError

class Admin(User):
    def get_permissions(self):
        return {"view_all", "edit_student", "create_admin", "assign_role",
                "approve_users", "manage_users", "view_fees", "delete_student",
                "manage_university_settings", "manage_academics", "view_audit"}

class Lecturer(User):
    def get_permissions(self):
        return {"view_my_courses", "add_attendance", "add_grades"}

class StudentUser(User):
    def get_permissions(self):
        return {"view_own_record", "view_own_grades", "view_own_fees", "view_own_courses"}

class Registrar(User):
    def get_permissions(self):
        return {"manage_students", "manage_enrollments", "view_all_students", "manage_fees"}
