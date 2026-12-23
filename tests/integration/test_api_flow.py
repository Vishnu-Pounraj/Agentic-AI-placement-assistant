from backend.app.models.assessment import MCQQuestion


def test_end_to_end_api_flow(client, test_db_session):
    # Seed minimal aptitude questions
    for d in (1, 2, 3):
        test_db_session.add(
            MCQQuestion(
                source_type="aptitude",
                topic="Quantitative",
                difficulty=d,
                question_text=f"Q diff {d}",
                options_json={"A": "1", "B": "2", "C": "3", "D": "4"},
                correct_option="A",
                explanation="Because A.",
            )
        )
    test_db_session.commit()

    # 1. Signup
    su = client.post(
        "/api/auth/signup",
        json={"full_name": "E2E Student", "email": "e2e@test.local", "password": "Password123"},
    )
    assert su.status_code == 201
    headers = {"Authorization": f"Bearer {su.json()['access_token']}"}

    # 2. Health check
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.json()["database"]["connected"] is True

    # 3. Tracker CRUD
    tr = client.post(
        "/api/tracker",
        headers=headers,
        json={"company_name": "Zoho", "role_title": "SDE", "status": "applied"},
    )
    assert tr.status_code == 201
    app_id = tr.json()["application"]["id"]
    upd = client.patch(f"/api/tracker/{app_id}", headers=headers, json={"status": "interview"})
    assert upd.status_code == 200
    assert upd.json()["application"]["status"] == "interview"

    # 4. Adaptive Aptitude Start -> Answer -> Finish
    st_resp = client.post("/api/aptitude/start", headers=headers, json={"total_questions": 3, "time_limit_seconds": 180})
    assert st_resp.status_code == 200
    sid = st_resp.json()["session_id"]
    qid = st_resp.json()["question"]["id"]
    ans = client.post("/api/aptitude/answer", headers=headers, json={"session_id": sid, "question_id": qid, "selected_option": "A"})
    assert ans.status_code == 200
    fin = client.post("/api/aptitude/finish", headers=headers, json={"session_id": sid})
    assert fin.status_code == 200
    assert fin.json()["done"] is True

    # 5. Gamification + Leaderboard + Analytics
    gam = client.get("/api/gamification/summary", headers=headers)
    assert gam.status_code == 200
    assert gam.json()["xp_total"] > 0

    lb = client.get("/api/gamification/leaderboard", headers=headers)
    assert lb.status_code == 200
    assert len(lb.json()["leaderboard"]) == 1

    an = client.get("/api/analytics/overview", headers=headers)
    assert an.status_code == 200
    assert an.json()["summary"]["applications_total"] == 1
    assert an.json()["summary"]["total_quizzes"] == 1
