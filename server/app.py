from flask import Flask, jsonify, request
from flask_cors import CORS
import requests

# Import mock database
from data import inventory

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# ============================================
# HELPER FUNCTIONS - OpenFoodFacts API
# ============================================

def search_openfoodfacts_by_name(search_term):
    """Search OpenFoodFacts API by product name"""
    url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={search_term}&json=1&page_size=5"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            # Extract relevant fields from each product
            products = []
            for product in data.get("products", []):
                products.append({
                    "product_name": product.get("product_name", "Unknown"),
                    "brands": product.get("brands", "Unknown"),
                    "barcode": product.get("code", ""),
                    "category": product.get("categories", "").split(",")[0] if product.get("categories") else "uncategorized"
                })
            return products
        return None
    except:
        return None


def search_openfoodfacts_by_barcode(barcode):
    """Search OpenFoodFacts API by barcode"""
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == 1:
                product = data.get("product", {})
                return {
                    "product_name": product.get("product_name", "Unknown"),
                    "brands": product.get("brands", "Unknown"),
                    "barcode": barcode,
                    "category": product.get("categories", "").split(",")[0] if product.get("categories") else "uncategorized"
                }
        return None
    except:
        return None


# ============================================
# ROUTES - Welcome
# ============================================

@app.route("/", methods=["GET"])
def welcome():
    """Welcome route - API overview"""
    return jsonify({
        "message": "Welcome to the Inventory Management API",
        "endpoints": {
            "GET /inventory": "Fetch all items",
            "GET /inventory/<id>": "Fetch single item",
            "POST /inventory": "Add new item",
            "PATCH /inventory/<id>": "Update an item",
            "DELETE /inventory/<id>": "Remove an item",
            "GET /api/search/name/<search_term>": "Search OpenFoodFacts by name",
            "GET /api/search/barcode/<barcode>": "Search OpenFoodFacts by barcode"
        }
    }), 200


# ============================================
# ROUTES - CRUD Operations
# ============================================

# READ: Get all inventory items
@app.route("/inventory", methods=["GET"])
def get_all_inventory():
    """Return all inventory items"""
    return jsonify(inventory), 200


# READ: Get single inventory item by ID
@app.route("/inventory/<int:id>", methods=["GET"])
def get_inventory_item(id):
    """Return single item by ID"""
    item = next((i for i in inventory if i["id"] == id), None)
    
    if item:
        return jsonify(item), 200
    
    return jsonify({"error": "Item not found"}), 404


# CREATE: Add new inventory item
@app.route("/inventory", methods=["POST"])
def add_inventory_item():
    """Add new item to inventory"""
    data = request.get_json()
    
    # Validate required fields
    if not data or "product_name" not in data:
        return jsonify({"error": "product_name is required"}), 400
    
    # Generate new ID
    new_id = max((i["id"] for i in inventory), default=0) + 1
    
    # Create new item
    new_item = {
        "id": new_id,
        "product_name": data.get("product_name"),
        "brands": data.get("brands", "Unknown"),
        "barcode": data.get("barcode", ""),
        "category": data.get("category", "uncategorized")
    }
    
    # Add to inventory
    inventory.append(new_item)
    
    return jsonify(new_item), 201


# UPDATE: Update inventory item
@app.route("/inventory/<int:id>", methods=["PATCH"])
def update_inventory_item(id):
    """Update existing item by ID"""
    data = request.get_json()
    
    # Find the item
    item = next((i for i in inventory if i["id"] == id), None)
    
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    # Update fields if provided
    if "product_name" in data:
        item["product_name"] = data["product_name"]
    if "brands" in data:
        item["brands"] = data["brands"]
    if "barcode" in data:
        item["barcode"] = data["barcode"]
    if "category" in data:
        item["category"] = data["category"]
    
    return jsonify(item), 200


# DELETE: Remove inventory item
@app.route("/inventory/<int:id>", methods=["DELETE"])
def delete_inventory_item(id):
    """Delete item by ID"""
    global inventory
    
    # Find the item
    item = next((i for i in inventory if i["id"] == id), None)
    
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    # Remove from inventory
    inventory = [i for i in inventory if i["id"] != id]
    
    return "", 204


# ============================================
# ROUTES - OpenFoodFacts API Search
# ============================================

# Search by product name
@app.route("/api/search/name/<search_term>", methods=["GET"])
def search_by_name(search_term):
    """Search OpenFoodFacts by product name"""
    results = search_openfoodfacts_by_name(search_term)
    
    if results is None:
        return jsonify({"error": "Failed to fetch from OpenFoodFacts"}), 500
    
    if len(results) == 0:
        return jsonify({"message": "No products found"}), 404
    
    return jsonify(results), 200


# Search by barcode
@app.route("/api/search/barcode/<barcode>", methods=["GET"])
def search_by_barcode(barcode):
    """Search OpenFoodFacts by barcode"""
    result = search_openfoodfacts_by_barcode(barcode)
    
    if result is None:
        return jsonify({"error": "Product not found or API error"}), 404
    
    return jsonify(result), 200


# ============================================
# Run the app
# ============================================

if __name__ == "__main__":
    app.run(port=5555, debug=True)