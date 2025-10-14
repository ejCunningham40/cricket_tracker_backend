from fastapi import status

from .conftest import *
from .helper_functions import *
from ..models import TrainingSession, User
from ..routers.training_session import get_db

from typing import Type

# ✅ Common override for database
app.dependency_overrides[get_db] = override_get_db


# ---------------------------
# 🔒 Authenticated Tests
# ---------------------------
class TestAuthenticatedTrainingSession:
    @pytest.fixture(autouse=True)
    def setup_authenticated_user(self):
        """Automatically applies to all tests in this class."""
        app.dependency_overrides[get_current_user] = override_get_current_user

    # ---------------------------
    # GET methods
    # ---------------------------
    def test_read_all(self, test_training_session):
        response = client.get("/training_sessions")
        assert response.status_code == status.HTTP_200_OK

        data = response.json()
        assert len(data) == 1
        assert_response_contains_payload(response_json=response.json(), payload=model_to_dict(test_training_session))

    def test_read_all_empty(self):
        response = client.get("/training_sessions")

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []

    def test_read_all_multiple_sessions(self, test_user, db_session):
        session1 = TrainingSession(user_id=test_user.id, notes="Session 1")  # type: ignore
        session2 = TrainingSession(user_id=test_user.id, notes="Session 2")  # type: ignore
        session3 = TrainingSession(user_id=99, notes="Session 3")  # type: ignore

        db_session.add_all([session1, session2, session3])
        db_session.commit()

        response = client.get("/training_sessions")
        data = response.json()
        assert len(data) == 2
        assert {s["notes"] for s in data} == {"Session 1", "Session 2"}
        assert_response_contains_payload(response_json=response.json(), payload=model_to_dict(session1))
        assert_response_contains_payload(response_json=response.json(), payload=model_to_dict(session2))

    # ---------------------------
    # POST methods
    # ---------------------------
    def test_create_training_session_successful(self, db_session):
        """Test training session created successfully."""
        payload = {
            "notes": "Test note",
            "bowling_length": 12,
            "technical_balls_bowled": 6,
            "target_balls_bowled": 4,
            "practice_balls_bowled": 10,
            "bowling_intensity": 7,
            "batting_length": 15,
            "batting_intensity": 5,
            "fielding_length": 2,
            "fielding_intensity": 2,
        }

        response = client.post("/training_sessions/create", json=payload)
        assert response.status_code == 201

        # Check response JSON
        assert_response_matches_payload(response_json=response.json(), payload=payload)

        response_json = response.json()
        created_id = response_json["id"]

        # Check model created in db
        model = db_session.query(TrainingSession).filter(TrainingSession.id == created_id).first()
        assert_model_created_in_db(model=model, payload=payload, model_class=TrainingSession)

    def test_create_training_session_minimal_successful(self, db_session):
        """Test training session created successfully."""
        payload = {
            "notes": "Test note",
            "bowling_length": 30,
            "practice_balls_bowled": 136,
            "bowling_intensity": 7,
        }

        response = client.post("/training_sessions/create", json=payload)
        assert response.status_code == 201

        response_json = response.json()

        # Check response JSON
        assert_response_matches_payload(response_json=response.json(), payload=payload)

        created_id = response_json["id"]
        print("CREATED ID-------> ", created_id)

        # Check model created in db
        model = db_session.query(TrainingSession).filter(TrainingSession.id == created_id).first()
        assert_model_created_in_db(model=model, payload=payload, model_class=TrainingSession)

    def test_create_training_session_invalid_field_type(self):
        """notes field in payload should be a string."""
        payload = {
            "notes": 12,
            "bowling_length": 12,
            "technical_balls_bowled": 6,
            "target_balls_bowled": 4,
            "practice_balls_bowled": 10,
            "bowling_intensity": 7,
            "batting_length": 15,
            "batting_intensity": 5,
            "fielding_length": 2,
            "fielding_intensity": 2,
        }

        response = client.post("/training_sessions/create", json=payload)
        assert response.status_code == 422

        # Assert validation error response
        assert_422_error_response(response_json=response.json(), msg="Input should be a valid string")

    def test_create_training_session_invalid_field_value(self):
        """notes field in payload should be a string."""
        payload = {
            "bowling_intensity": 100,
        }

        response = client.post("/training_sessions/create", json=payload)
        assert response.status_code == 422

        # Assert validation error response
        assert_422_error_response(response_json=response.json(), msg="Input should be less than or equal to 10")

    def test_create_training_session_no_payload(self):
        """No payload in request."""
        payload = {}

        response = client.post("/training_sessions/create", json=payload)
        assert response.status_code == 422

        # Assert validation error response
        msg = "At least one field must be provided to create a training session."
        assert_422_error_response(response_json=response.json(), msg=msg)

    # ---------------------------
    # PATCH methods
    # ---------------------------
    def test_update_training_session_successful(self, test_training_session, db_session):
        """Test PATCH updates selected fields while leaving others unchanged."""

        payload = {
            'notes': 'Changed note.',
            'bowling_length': 5,
        }

        # Call PATCH endpoint
        response = client.patch(f"/training_sessions/{test_training_session.id}", json=payload)
        assert response.status_code == 200

        # Check response JSON
        assert_response_matches_payload(response_json=response.json(), payload=payload)

        # Check model updated in db
        model = db_session.query(TrainingSession).filter(TrainingSession.id == test_training_session.id).first()
        assert_model_updated_in_db(model=model, payload=payload, original_model=test_training_session)

    def test_update_training_session_all_successful(self, test_training_session, db_session):
        """Test updating all fields of a training session (full update / PUT semantics)."""

        payload = {
            "notes": "Completely new notes",
            "bowling_length": 20,
            "technical_balls_bowled": 10,
            "target_balls_bowled": 8,
            "practice_balls_bowled": 15,
            "bowling_intensity": 7,
            "batting_length": 25,
            "batting_intensity": 6,
            "fielding_length": 30,
            "fielding_intensity": 8
        }

        # Call PATCH endpoint
        response = client.patch(f"/training_sessions/{test_training_session.id}", json=payload)
        assert response.status_code == 200

        # Check response JSON
        assert_response_matches_payload(response_json=response.json(), payload=payload)

        # Check model updated in db
        model = db_session.query(TrainingSession).filter(TrainingSession.id == test_training_session.id).first()
        assert_model_updated_in_db(model=model, payload=payload, original_model=test_training_session)

    def test_update_no_changes(self, test_training_session, db_session):
        payload = {
            "notes": test_training_session.notes,
            "bowling_length": test_training_session.bowling_length,
        }

        # Call PATCH endpoint
        response = client.patch(f"/training_sessions/{test_training_session.id}", json=payload)
        assert response.status_code == 200

        # Check response JSON
        assert_response_matches_payload(response_json=response.json(), payload=payload)

        # Check model updated in db
        model = db_session.query(TrainingSession).filter(TrainingSession.id == test_training_session.id).first()
        assert_model_updated_in_db(model=model, payload=payload, original_model=test_training_session)

    def test_update_invalid_field_type(self, test_training_session):
        """Test PATCH updates fails because of invalid field type."""
        payload = {
            'notes': 5,
            'bowling_length': 'INVALID',
        }

        # Call PATCH endpoint
        response = client.patch(f"/training_sessions/{test_training_session.id}", json=payload)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

        assert_422_error_response(response_json=response.json(), msg="Input should be a valid string")

    def test_update_invalid_field_value(self, test_training_session):
        """Test PATCH updates fails because of invalid field type."""
        payload = {
            "bowling_intensity": 100,
        }

        # Call PATCH endpoint
        response = client.patch(f"/training_sessions/{test_training_session.id}", json=payload)
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

        assert_422_error_response(response_json=response.json(), msg="Input should be less than or equal to 10")

    def test_update_training_session_no_payload(self, test_training_session):
        """No payload in request."""
        payload = {}

        response = client.patch("/training_sessions/1", json=payload)
        assert response.status_code == 422

        # Assert validation error response
        msg = "Value error, At least one field must be provided to create a training session."
        assert_422_error_response(response_json=response.json(), msg=msg)

    def test_update_bad_session_id(self, test_training_session):
        payload = {"notes": "Bad id"}
        response = client.patch("/training_sessions/9999", json=payload)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    def test_update_session_not_belonging_to_user(self, test_user, db_session):
        payload = {"notes": "Trying to update"}

        session = TrainingSession(user_id=99, notes="Unique test note")
        db_session.add(session)
        db_session.commit()
        db_session.refresh(session)

        model = db_session.query(TrainingSession).filter(TrainingSession.notes == "Unique test note").first()
        session_id = model.id

        response = client.patch(f"/training_sessions/{session_id}", json=payload)
        assert response.status_code == 401


# ---------------------------
# 🚫 Unauthenticated Tests
# ---------------------------
class TestUnauthenticatedTrainingSession:
    @pytest.fixture(autouse=True)
    def setup_no_auth(self):
        """Disable authentication for all tests in this class."""
        app.dependency_overrides[get_current_user] = lambda: None

    def test_read_all_unauthenticated(self):
        response = client.get("/training_sessions")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["detail"] == "Authentication failed"

    def test_create_unauthenticated(self):
        payload = {"notes": "Unauthorized attempt"}
        response = client.post("/training_sessions/create", json=payload)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_unauthenticated(self):
        payload = {"notes": "Unauthorized attempt"}
        response = client.patch("/training_sessions/1", json=payload)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
