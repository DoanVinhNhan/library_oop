from app.models.user import Member, Librarian, Admin

class UserFactory:
    """
    Factory Pattern to create User objects based on role.
    """
    @staticmethod
    def create_user(role, **kwargs):
        role_upper = role.upper()
        if role_upper == 'MEMBER':
            return Member(role='MEMBER', **kwargs)
        elif role_upper == 'LIBRARIAN':
            return Librarian(role='LIBRARIAN', **kwargs)
        elif role_upper == 'ADMIN':
            return Admin(role='ADMIN', **kwargs)
        else:
            raise ValueError(f"Invalid role: {role}")
