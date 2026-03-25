from app import app
from models import db, User, Task
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash


def populate_database():
    with app.app_context():
        db.drop_all()
        db.create_all()

        print("Creating users...")
        admin = User(username='admin', password=generate_password_hash(secrets.token_urlsafe(8)), is_admin=True)
        db.session.add(admin)

        users = [
            User(username='john', password=generate_password_hash(secrets.token_urlsafe(8))),
            User(username='alice', password=generate_password_hash(secrets.token_urlsafe(8))),
            User(username='bob', password=generate_password_hash(secrets.token_urlsafe(8))),
            User(username='susan', password=generate_password_hash(secrets.token_urlsafe(8))),
            User(username='mike', password=generate_password_hash(secrets.token_urlsafe(8)))
        ]

        for user in users:
            db.session.add(user)

        db.session.commit()
        print("Users created successfully!")

        print("Creating tasks...")
        descriptions = [
            "Complete the project documentation by Friday.",
            "Call the client to discuss requirements.",
            "<b>Important:</b> Submit the expense report.",
            "Research new technologies for upcoming project.",
            "Prepare presentation for team meeting.",
            "<script>alert('XSS Test')</script>",
            "Follow up with marketing about campaign launch.",
            "Fix bugs in login functionality.",
            "Update website content with new information.",
            "Review pull requests from team members."
        ]

        all_users = User.query.all()
        for i, user in enumerate(all_users):
            num_tasks = 3 + (i % 3)
            for j in range(num_tasks):
                desc_index = (i + j) % len(descriptions)
                days_ago = (i * 2) + j

                task = Task(
                    title=f"Task {j + 1} for {user.username}",
                    description=descriptions[desc_index],
                    created_at=datetime.utcnow() - timedelta(days=days_ago),
                    completed=(j % 3 == 0),
                    user_id=user.id
                )
                db.session.add(task)

        db.session.commit()
        print("Tasks created successfully!")

if __name__ == "__main__":
    populate_database()