from app.models import db
from app.models.user import User

class AccountDAO:
    def find_by_username(self, username):
        return User.query.filter_by(username=username).first()

    def find_by_email(self, email):
        return User.query.filter_by(email=email).first()

    def find_by_id(self, user_id):
        return User.query.get(user_id)

    def save(self, user):
        db.session.add(user)
        db.session.commit()
        return user

class MemberDAO(AccountDAO):
    def find_all_members(self):
        return User.query.filter_by(role='MEMBER').all()
