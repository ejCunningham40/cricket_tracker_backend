# from fastapi import status
#
# from .utils import *
# from ..models import Items
# from ..routers.admin import get_current_user, get_db
#
# app.dependency_overrides[get_db] = override_get_db
# app.dependency_overrides[get_current_user] = override_get_current_user
#
#
# def test_admin_read_all_authenticated(test_item):
#     response = client.get("/admin/item")
#     assert response.status_code == status.HTTP_200_OK
#     assert response.json() == [{'active': False, 'title': 'Learn to code!',
#                                 'description': 'Need to learn everyday!', 'id': 1, 'owner_id': 1,
#                                 'value': 5}]
#
#
# def test_admin_delete_item(test_item):
#     response = client.delete("/admin/item/1")
#     assert response.status_code == 204
#
#     db = TestingSessionLocal()
#     model = db.query(Items).filter(Items.id == 1).first()
#     assert model is None
#
#
# def test_admin_delete_item_not_found():
#     response = client.delete("/admin/item/9999")
#     assert response.status_code == 404
#     assert response.json() == {'detail': 'Item not found.'}
#
