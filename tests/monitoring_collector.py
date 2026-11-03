"""Disposable CTFd collector for the local Docker smoke test only."""
from CTFd import create_app
from CTFd.models import Challenges, Flags, Pages, Solves, Teams, Users, db
from CTFd.plugins.tecart_capture import TecartChallenge, load
from CTFd.utils import set_config

app = create_app("CTFd.config.TestingConfig")
app.config.update(SERVER_NAME=None, DEBUG=False)
with app.app_context():
    from CTFd.plugins.tecart_extras import load as load_extras
    load(app)
    db.session.add(Pages(route="index", title="Home", content="Monitoring smoke test", format="html", draft=False))
    db.session.commit()
    load_extras(app)
    for key, value in {"setup": True, "ctf_name": "Monitoring smoke test", "ctf_theme": "tecart", "user_mode": "teams", "challenge_visibility": "private", "score_visibility": "public", "account_visibility": "public", "verify_emails": False}.items():
        set_config(key, value)
    team = Teams(name="Smoke Team")
    db.session.add(team)
    db.session.flush()
    db.session.add_all([
        Users(name="smoke-admin", email="admin@example.test", password="smoke-test-only", type="admin"),
        Users(name="smoke-user", email="user@example.test", password="smoke-test-only", team_id=team.id),
        Challenges(id=9, name="HTTP test", category="Web", type="standard", state="visible", value=100, description="Test", logic="any"),
        Challenges(id=13, name="TCP test", category="Pwn", type="standard", state="visible", value=100, description="Test", logic="any"),
        TecartChallenge(id=17, name="Final submission test", category="Web", type="tecart", state="visible", value=100, description="Test", logic="any"),
    ])
    db.session.flush()
    db.session.add(Flags(challenge_id=9, type="static", content="tecart{smoke-test}"))
    db.session.add(Flags(challenge_id=17, type="static", content="TecFest26{monitor-smoke}"))
    # Match the existing seed: team solves can legitimately have no user_id.
    db.session.add(Solves(challenge_id=13, team_id=team.id, user_id=None,
                         provided="TecFest26{legacy-demo}", ip="198.51.100.10"))
    db.session.commit()

app.run(host="0.0.0.0", port=8000, threaded=True, debug=False, use_reloader=False)
