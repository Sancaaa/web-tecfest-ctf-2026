from CTFd import create_app
from CTFd.models import db, Challenges

app = create_app()
with app.app_context():
    # Convert all demo challenges to tecart
    challenges = Challenges.query.all()
    for c in challenges:
        db.session.execute("INSERT IGNORE INTO tecart_challenges (id) VALUES (:id)", {"id": c.id})
        c.type = "tecart"
    db.session.commit()
    print("Updated", len(challenges), "challenges to type 'tecart'")
