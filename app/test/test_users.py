from fastapi import status

from .conftest import *
from ..routers.users import get_db
from .helper_functions import *

# ✅ Common override for database
app.dependency_overrides[get_db] = override_get_db


# ---------------------------
# 🔒 Authenticated Tests
# ---------------------------
class TestAuthenticatedUser:
    @pytest.fixture(autouse=True)
    def setup_authenticated_user(self):
        """Automatically applies to all tests in this class."""
        app.dependency_overrides[get_current_user] = override_get_current_user

    # ---------------------------
    # GET methods
    # ---------------------------
    def test_return_user(self, test_user):
        response = client.get("/user")

        assert response.status_code == status.HTTP_200_OK
        assert_response_matches_payload(response_json=response.json(), payload=model_to_dict(test_user))

    # ---------------------------
    # PATCH methods
    # ---------------------------
    def test_change_password_success(self, test_user):
        payload = {
            "password": "testpassword",
            "new_password": "newpassword"
        }
        response = client.patch("/user/password", json=payload)
        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_change_password_invalid_current_password(self, test_user):
        payload = {
            "password": "wrong_password",
            "new_password": "newpassword"
        }
        response = client.patch("/user/password", json=payload)

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json() == {'detail': 'Error on password change.'}

    def test_update_user_successful(self, test_user, db_session):
        payload = {
            'phone_number': '(121) 121 0121'
        }

        # Call PATCH endpoint
        response = client.patch("/user", json=payload)
        assert response.status_code == status.HTTP_200_OK

        # Check response JSON
        assert_response_matches_payload(response_json=response.json(), payload=payload)

        # Check model updated in db
        model = db_session.query(User).filter(User.id == test_user.id).first()
        assert_model_updated_in_db(model=model, payload=payload, original_model=test_user)

    # ---------------------------
    # PATCH methods
    # ---------------------------
    def test_delete_user_successful(self, test_user, db_session):
        user_id = test_user.id

        response = client.delete("/user")

        assert response.status_code == status.HTTP_204_NO_CONTENT

        model = db_session.query(User).filter(User.id == user_id).first()
        assert model is None


# ---------------------------
# 🚫 Unauthenticated Tests
# ---------------------------
class TestUnauthenticatedUser:
    @pytest.fixture(autouse=True)
    def setup_no_auth(self):
        """Disable authentication for all tests in this class."""
        app.dependency_overrides[get_current_user] = lambda: None

    def test_get_user_unauthenticated(self):
        response = client.get("/user")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.json()["detail"] == "Authentication failed"

    def test_change_password_unauthenticated(self):
        payload = {
            "password": "testpassword",
            "new_password": "newpassword"
        }
        response = client.patch("/user/password", json=payload)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_update_user_unauthenticated(self):
        payload = {"phone_number": "123456789"}
        response = client.patch("/user", json=payload)
        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    def test_delete_user_unauthenticated(self):
        response = client.delete("/user")
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
