# from fastapi import status
#
# from .utils import *
#
#
# # Override dependencies inside the test function so fixtures are available
# def test_read_all_authenticated(test_training_session, test_user):
#     # Call the endpoint
#     response = client.get("/training_sessions")
#
#     # Check response
#     assert response.status_code == status.HTTP_200_OK
#
#     data = response.json()
#     # Verify the response contains the training session created in the fixture
#     assert len(data) == 1
#     assert data[0]["notes"] == test_training_session.notes
#     assert data[0]["bowling_length"] == test_training_session.bowling_length
#
#
# def test_create_training_session_successful(test_user, db_session):
#     payload = {
#         "notes": "New session notes",
#         "bowling_length": 12,
#         "technical_balls_bowled": 6,
#         "target_balls_bowled": 4,
#         "practice_balls_bowled": 10,
#         "bowling_intensity": 7,
#         "batting_length": 15,
#         "batting_intensity": 5,
#         "fielding_length": 20,
#         "fielding_intensity": 6
#     }
#
#     response = client.post("/training_sessions/create", json=payload)
#     assert response.status_code == status.HTTP_201_CREATED
#
#     created_session = db_session.query(TrainingSession).filter(
#         TrainingSession.user_id == test_user.id,
#         TrainingSession.notes == payload["notes"]
#     ).first()
#
#     assert created_session is not None
#
#
#
