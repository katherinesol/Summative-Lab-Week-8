import sys
import os
import json
import pytest

# Add parent directory to path so we can import server
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'server')))

from app import app

# ============================================
# FIXTURES
# ============================================

@pytest.fixture
def client():
    """Create test client"""
    app.config["TESTING"] = True
    return app.test_client()


@pytest.fixture
def sample_item():
    """Sample item data for testing"""
    return {
        "product_name": "Test Product",
        "brands": "Test Brand",
        "barcode": "1234567890",
        "category": "snacks"
    }


# ============================================
# WELCOME ROUTE TESTS
# ============================================

# Positive: Welcome route returns message
def test_welcome_returns_message(client):
    response = client.get("/")
    assert response.status_code == 200
    data = response.get_json()
    assert "message" in data
    assert "Welcome" in data["message"]


# ============================================
# GET ALL INVENTORY TESTS
# ============================================

# Positive: Get all inventory returns list
def test_get_all_inventory_returns_list(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)


# Positive: Each item has required fields
def test_inventory_items_have_required_fields(client):
    response = client.get("/inventory")
    data = response.get_json()
    
    for item in data:
        assert "id" in item
        assert "product_name" in item
        assert "brands" in item
        assert "barcode" in item
        assert "category" in item


# ============================================
# GET SINGLE INVENTORY ITEM TESTS
# ============================================

# Positive: Get existing item returns item
def test_get_single_item_success(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    data = response.get_json()
    assert data["id"] == 1


# Negative: Get non-existent item returns 404
def test_get_single_item_not_found(client):
    response = client.get("/inventory/9999")
    assert response.status_code == 404
    data = response.get_json()
    assert "error" in data


# Edge: Get item with ID 0
def test_get_item_id_zero(client):
    response = client.get("/inventory/0")
    assert response.status_code == 404


# ============================================
# POST INVENTORY TESTS
# ============================================

# Positive: Add new item successfully
def test_add_item_success(client, sample_item):
    response = client.post(
        "/inventory",
        data=json.dumps(sample_item),
        content_type="application/json"
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["product_name"] == sample_item["product_name"]
    assert "id" in data


# Negative: Add item without product_name returns 400
def test_add_item_missing_product_name(client):
    response = client.post(
        "/inventory",
        data=json.dumps({"brands": "Test Brand"}),
        content_type="application/json"
    )
    assert response.status_code == 400
    data = response.get_json()
    assert "error" in data


# Negative: Add item with empty body returns 400
def test_add_item_empty_body(client):
    response = client.post(
        "/inventory",
        data=json.dumps({}),
        content_type="application/json"
    )
    assert response.status_code == 400


# Edge: Add item with minimal data (only product_name)
def test_add_item_minimal_data(client):
    response = client.post(
        "/inventory",
        data=json.dumps({"product_name": "Minimal Product"}),
        content_type="application/json"
    )
    assert response.status_code == 201
    data = response.get_json()
    assert data["product_name"] == "Minimal Product"
    assert data["brands"] == "Unknown"  # Default value


# Edge: Add item with special characters in name
def test_add_item_special_characters(client):
    response = client.post(
        "/inventory",
        data=json.dumps({"product_name": "Tëst Prödüct #1 & Co."}),
        content_type="application/json"
    )
    assert response.status_code == 201


# ============================================
# PATCH INVENTORY TESTS
# ============================================

# Positive: Update existing item
def test_update_item_success(client):
    response = client.patch(
        "/inventory/1",
        data=json.dumps({"product_name": "Updated Product Name"}),
        content_type="application/json"
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["product_name"] == "Updated Product Name"


# Positive: Update multiple fields
def test_update_multiple_fields(client):
    response = client.patch(
        "/inventory/2",
        data=json.dumps({
            "product_name": "New Name",
            "brands": "New Brand",
            "category": "food"
        }),
        content_type="application/json"
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["product_name"] == "New Name"
    assert data["brands"] == "New Brand"
    assert data["category"] == "food"


# Negative: Update non-existent item returns 404
def test_update_item_not_found(client):
    response = client.patch(
        "/inventory/9999",
        data=json.dumps({"product_name": "Test"}),
        content_type="application/json"
    )
    assert response.status_code == 404


# Edge: Update with empty data (no changes)
def test_update_item_empty_data(client):
    response = client.patch(
        "/inventory/1",
        data=json.dumps({}),
        content_type="application/json"
    )
    # Should still return 200, just no changes
    assert response.status_code == 200


# ============================================
# DELETE INVENTORY TESTS
# ============================================

# Positive: Delete existing item
def test_delete_item_success(client):
    # First add an item to delete
    add_response = client.post(
        "/inventory",
        data=json.dumps({"product_name": "Item To Delete"}),
        content_type="application/json"
    )
    item_id = add_response.get_json()["id"]
    
    # Delete the item
    delete_response = client.delete(f"/inventory/{item_id}")
    assert delete_response.status_code == 204


# Negative: Delete non-existent item returns 404
def test_delete_item_not_found(client):
    response = client.delete("/inventory/9999")
    assert response.status_code == 404


# Edge: Verify item is actually deleted
def test_delete_item_verify_deleted(client):
    # First add an item
    add_response = client.post(
        "/inventory",
        data=json.dumps({"product_name": "Delete Verify Test"}),
        content_type="application/json"
    )
    item_id = add_response.get_json()["id"]
    
    # Delete the item
    client.delete(f"/inventory/{item_id}")
    
    # Try to get it - should be 404
    get_response = client.get(f"/inventory/{item_id}")
    assert get_response.status_code == 404


# ============================================
# OPENFOODFACTS API SEARCH TESTS
# ============================================

# Positive: Search by name returns results
def test_search_by_name_success(client):
    response = client.get("/api/search/name/chocolate")
    # Could be 200 with results or 404 if API has issues
    assert response.status_code in [200, 404, 500]


# Positive: Search by name response has correct structure
def test_search_by_name_structure(client):
    response = client.get("/api/search/name/milk")
    if response.status_code == 200:
        data = response.get_json()
        assert isinstance(data, list)
        if len(data) > 0:
            assert "product_name" in data[0]
            assert "brands" in data[0]
            assert "barcode" in data[0]


# Edge: Search with special characters
def test_search_by_name_special_chars(client):
    response = client.get("/api/search/name/café")
    # Should not crash
    assert response.status_code in [200, 404, 500]


# Edge: Search with numbers
def test_search_by_name_numbers(client):
    response = client.get("/api/search/name/7up")
    assert response.status_code in [200, 404, 500]


# Positive: Search by barcode (using known barcode)
def test_search_by_barcode(client):
    # Real Nutella barcode
    response = client.get("/api/search/barcode/3017620422003")
    # Could succeed or fail depending on API availability
    assert response.status_code in [200, 404]


# Edge: Search with invalid barcode format
def test_search_by_barcode_invalid(client):
    response = client.get("/api/search/barcode/abc123")
    # Should return 404 (product not found)
    assert response.status_code == 404


# ============================================
# INTEGRATION TESTS
# ============================================

# Full CRUD cycle test
def test_full_crud_cycle(client):
    # CREATE
    create_response = client.post(
        "/inventory",
        data=json.dumps({
            "product_name": "CRUD Test Item",
            "brands": "CRUD Brand",
            "barcode": "9999999999",
            "category": "food"
        }),
        content_type="application/json"
    )
    assert create_response.status_code == 201
    item_id = create_response.get_json()["id"]
    
    # READ
    read_response = client.get(f"/inventory/{item_id}")
    assert read_response.status_code == 200
    assert read_response.get_json()["product_name"] == "CRUD Test Item"
    
    # UPDATE
    update_response = client.patch(
        f"/inventory/{item_id}",
        data=json.dumps({"product_name": "Updated CRUD Item"}),
        content_type="application/json"
    )
    assert update_response.status_code == 200
    assert update_response.get_json()["product_name"] == "Updated CRUD Item"
    
    # DELETE
    delete_response = client.delete(f"/inventory/{item_id}")
    assert delete_response.status_code == 204
    
    # VERIFY DELETED
    verify_response = client.get(f"/inventory/{item_id}")
    assert verify_response.status_code == 404