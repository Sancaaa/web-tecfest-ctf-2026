import io
from werkzeug.datastructures import FileStorage
from CTFd import create_app
from CTFd.models import db, Challenges, ChallengeFiles, Tags
from CTFd.utils.uploads import upload_file

app = create_app()
with app.app_context():
    # Target challenges: id 1 and id 2
    for cid in [1, 2]:
        chal = Challenges.query.filter_by(id=cid).first()
        if not chal:
            continue
        
        # Set description with howdy image and prompt text
        chal.description = (
            "Did you know basic encoding? Need deleting spaces? howd?\n\n"
            '<div class="challenge-desc__illustration">'
            '<img src="/themes/tecart/static/img/demo/howdy.png" alt="Challenge Illustration" class="challenge-illustration-img">'
            '</div>'
        )
        chal.attribution = "wondping0"
        
        # Ensure tag 'baby' exists
        has_baby_tag = Tags.query.filter_by(challenge_id=cid, value="baby").first()
        if not has_baby_tag:
            tag = Tags(challenge_id=cid, value="baby")
            db.session.add(tag)
            
        # Attach cipher.txt if not already attached
        existing = ChallengeFiles.query.filter_by(challenge_id=cid).all()
        has_cipher = any("cipher.txt" in f.location for f in existing)
        if not has_cipher:
            file_bytes = b"hello world\n"
            file_storage = FileStorage(
                stream=io.BytesIO(file_bytes),
                filename="cipher.txt",
                content_type="text/plain",
            )
            f_row = upload_file(file=file_storage, type="challenge", challenge_id=cid)
            print(f"Uploaded cipher.txt for challenge {cid}: {f_row.location}")
        else:
            print(f"Challenge {cid} already has cipher.txt")

    db.session.commit()
    print("Updated challenge 1 and 2 successfully")
