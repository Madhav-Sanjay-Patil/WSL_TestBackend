from app import create_app
from app.models import db, User, Topic, LearningPath, LearnerProficiency, Activity
from werkzeug.security import generate_password_hash

def seed_data():
    app = create_app()
    with app.app_context():
        # Clear existing data (optional, be careful)
        db.drop_all()
        db.create_all()

        # Create Users
        password_hash = generate_password_hash('password123')
        learner = User(username='learner1', password_hash=password_hash, role='learner')
        teacher = User(username='teacher1', password_hash=password_hash, role='teacher')
        admin = User(username='admin1', password_hash=password_hash, role='admin')
        db.session.add_all([learner, teacher, admin])
        db.session.commit()

        # Create Topics
        t1 = Topic(name='Python Basics', description='Introduction to Python')
        t2 = Topic(name='Flask Framework', description='Web development with Flask')
        t3 = Topic(name='Database Design', description='Relational databases and SQL')
        t4 = Topic(name='Advanced Navigation', description='Complex logic for navigation')
        db.session.add_all([t1, t2, t3, t4])
        db.session.commit()

        # Create Learning Paths (Prerequisites)
        # Python Basics -> Flask Framework
        # Python Basics -> Database Design
        # Flask Framework -> Advanced Navigation
        # Database Design -> Advanced Navigation
        p1 = LearningPath(prerequisite_id=t1.id, successor_id=t2.id)
        p2 = LearningPath(prerequisite_id=t1.id, successor_id=t3.id)
        p3 = LearningPath(prerequisite_id=t2.id, successor_id=t4.id)
        p4 = LearningPath(prerequisite_id=t3.id, successor_id=t4.id)
        db.session.add_all([p1, p2, p3, p4])
        db.session.commit()

        # Create Learner Proficiency
        # Learner 1 has mastered Python Basics, but struggling with Flask
        prof1 = LearnerProficiency(user_id=learner.id, topic_id=t1.id, proficiency=0.9)
        prof2 = LearnerProficiency(user_id=learner.id, topic_id=t2.id, proficiency=0.5)
        db.session.add_all([prof1, prof2])
        db.session.commit()

        # Create Activities
        a1 = Activity(user_id=learner.id, topic_id=t1.id, activity_type='reading', duration_minutes=30)
        a2 = Activity(user_id=learner.id, topic_id=t1.id, activity_type='coding', duration_minutes=60)
        a3 = Activity(user_id=learner.id, topic_id=t2.id, activity_type='reading', duration_minutes=45)
        db.session.add_all([a1, a2, a3])
        db.session.commit()

        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_data()
