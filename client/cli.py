import requests

# Base URL for Flask API
BASE_URL = "http://localhost:5555"


# ============================================
# HELPER FUNCTIONS - API Calls
# ============================================

def get_all_inventory():
    """Fetch all inventory items from API"""
    try:
        response = requests.get(f"{BASE_URL}/inventory")
        return response.json(), response.status_code
    except:
        return None, 500


def get_inventory_item(item_id):
    """Fetch single inventory item by ID"""
    try:
        response = requests.get(f"{BASE_URL}/inventory/{item_id}")
        return response.json(), response.status_code
    except:
        return None, 500


def add_inventory_item(item_data):
    """Add new item to inventory"""
    try:
        response = requests.post(
            f"{BASE_URL}/inventory",
            json=item_data,
            headers={"Content-Type": "application/json"}
        )
        return response.json(), response.status_code
    except:
        return None, 500


def update_inventory_item(item_id, item_data):
    """Update existing inventory item"""
    try:
        response = requests.patch(
            f"{BASE_URL}/inventory/{item_id}",
            json=item_data,
            headers={"Content-Type": "application/json"}
        )
        return response.json(), response.status_code
    except:
        return None, 500


def delete_inventory_item(item_id):
    """Delete inventory item by ID"""
    try:
        response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
        return response.status_code
    except:
        return 500


def search_api_by_name(search_term):
    """Search OpenFoodFacts by product name"""
    try:
        response = requests.get(f"{BASE_URL}/api/search/name/{search_term}")
        return response.json(), response.status_code
    except:
        return None, 500


def search_api_by_barcode(barcode):
    """Search OpenFoodFacts by barcode"""
    try:
        response = requests.get(f"{BASE_URL}/api/search/barcode/{barcode}")
        return response.json(), response.status_code
    except:
        return None, 500


# ============================================
# DISPLAY FUNCTIONS
# ============================================

def display_menu():
    """Display main menu options"""
    print("\n" + "=" * 45)
    print("       INVENTORY MANAGEMENT SYSTEM")
    print("=" * 45)
    print("1. View all inventory")
    print("2. View single item")
    print("3. Add new item (manual)")
    print("4. Update item")
    print("5. Delete item")
    print("6. Search OpenFoodFacts API")
    print("7. Exit")
    print("=" * 45)


def display_item(item):
    """Display a single inventory item"""
    print(f"\n  ID: {item['id']}")
    print(f"  Product: {item['product_name']}")
    print(f"  Brand: {item['brands']}")
    print(f"  Barcode: {item['barcode']}")
    print(f"  Category: {item['category']}")


def display_items(items):
    """Display list of inventory items"""
    if not items:
        print("\n  No items found.")
        return
    
    print(f"\n  {'ID':<5} {'Product Name':<30} {'Brand':<20} {'Category':<15}")
    print("  " + "-" * 70)
    
    for item in items:
        print(f"  {item['id']:<5} {item['product_name'][:28]:<30} {item['brands'][:18]:<20} {item['category'][:13]:<15}")


# ============================================
# MENU ACTIONS
# ============================================

def action_view_all():
    """View all inventory items"""
    print("\n--- All Inventory Items ---")
    
    data, status = get_all_inventory()
    
    if status == 200:
        display_items(data)
        print(f"\n  Total items: {len(data)}")
    else:
        print("  Error: Could not fetch inventory.")


def action_view_single():
    """View a single inventory item"""
    print("\n--- View Single Item ---")
    
    try:
        item_id = int(input("  Enter item ID: "))
    except ValueError:
        print("  Error: Invalid ID. Must be a number.")
        return
    
    data, status = get_inventory_item(item_id)
    
    if status == 200:
        display_item(data)
    elif status == 404:
        print(f"  Error: Item with ID {item_id} not found.")
    else:
        print("  Error: Could not fetch item.")


def action_add_manual():
    """Manually add a new item to inventory"""
    print("\n--- Add New Item (Manual) ---")
    
    product_name = input("  Product name: ").strip()
    if not product_name:
        print("  Error: Product name is required.")
        return
    
    brands = input("  Brand: ").strip() or "Unknown"
    barcode = input("  Barcode (optional): ").strip()
    category = input("  Category (beverages/snacks/food): ").strip() or "uncategorized"
    
    item_data = {
        "product_name": product_name,
        "brands": brands,
        "barcode": barcode,
        "category": category
    }
    
    data, status = add_inventory_item(item_data)
    
    if status == 201:
        print("\n  Item added successfully!")
        display_item(data)
    else:
        print("  Error: Could not add item.")


def action_update():
    """Update an existing inventory item"""
    print("\n--- Update Item ---")
    
    try:
        item_id = int(input("  Enter item ID to update: "))
    except ValueError:
        print("  Error: Invalid ID. Must be a number.")
        return
    
    # First check if item exists
    data, status = get_inventory_item(item_id)
    if status != 200:
        print(f"  Error: Item with ID {item_id} not found.")
        return
    
    print(f"\n  Current item:")
    display_item(data)
    
    print("\n  Enter new values (leave blank to keep current):")
    
    product_name = input(f"  Product name [{data['product_name']}]: ").strip()
    brands = input(f"  Brand [{data['brands']}]: ").strip()
    barcode = input(f"  Barcode [{data['barcode']}]: ").strip()
    category = input(f"  Category [{data['category']}]: ").strip()
    
    # Build update data (only include non-empty fields)
    update_data = {}
    if product_name:
        update_data["product_name"] = product_name
    if brands:
        update_data["brands"] = brands
    if barcode:
        update_data["barcode"] = barcode
    if category:
        update_data["category"] = category
    
    if not update_data:
        print("  No changes made.")
        return
    
    data, status = update_inventory_item(item_id, update_data)
    
    if status == 200:
        print("\n  Item updated successfully!")
        display_item(data)
    else:
        print("  Error: Could not update item.")


def action_delete():
    """Delete an inventory item"""
    print("\n--- Delete Item ---")
    
    try:
        item_id = int(input("  Enter item ID to delete: "))
    except ValueError:
        print("  Error: Invalid ID. Must be a number.")
        return
    
    # First check if item exists
    data, status = get_inventory_item(item_id)
    if status != 200:
        print(f"  Error: Item with ID {item_id} not found.")
        return
    
    print(f"\n  Item to delete:")
    display_item(data)
    
    confirm = input("\n  Are you sure? (y/n): ").strip().lower()
    
    if confirm != "y":
        print("  Deletion cancelled.")
        return
    
    status = delete_inventory_item(item_id)
    
    if status == 204:
        print("  Item deleted successfully!")
    else:
        print("  Error: Could not delete item.")


def action_search_api():
    """Search OpenFoodFacts API"""
    print("\n--- Search OpenFoodFacts API ---")
    print("  1. Search by product name")
    print("  2. Search by barcode")
    
    choice = input("\n  Enter choice (1-2): ").strip()
    
    if choice == "1":
        search_term = input("  Enter product name: ").strip()
        if not search_term:
            print("  Error: Search term required.")
            return
        
        print(f"\n  Searching for '{search_term}'...")
        data, status = search_api_by_name(search_term)
        
        if status == 200 and data:
            print(f"\n  Found {len(data)} result(s):\n")
            for i, product in enumerate(data, 1):
                print(f"  [{i}] {product['product_name']} - {product['brands']}")
                print(f"      Barcode: {product['barcode']}")
                print(f"      Category: {product['category']}\n")
            
            # Option to add to inventory
            add_choice = input("  Add one to inventory? Enter number (or 'n' to skip): ").strip()
            
            if add_choice.isdigit() and 1 <= int(add_choice) <= len(data):
                selected = data[int(add_choice) - 1]
                result, add_status = add_inventory_item(selected)
                
                if add_status == 201:
                    print("\n  Added to inventory!")
                    display_item(result)
                else:
                    print("  Error: Could not add to inventory.")
        
        elif status == 404:
            print("  No products found.")
        else:
            print("  Error: Could not search API.")
    
    elif choice == "2":
        barcode = input("  Enter barcode: ").strip()
        if not barcode:
            print("  Error: Barcode required.")
            return
        
        print(f"\n  Searching for barcode '{barcode}'...")
        data, status = search_api_by_barcode(barcode)
        
        if status == 200:
            print("\n  Found product:")
            print(f"  Product: {data['product_name']}")
            print(f"  Brand: {data['brands']}")
            print(f"  Barcode: {data['barcode']}")
            print(f"  Category: {data['category']}")
            
            # Option to add to inventory
            add_choice = input("\n  Add to inventory? (y/n): ").strip().lower()
            
            if add_choice == "y":
                result, add_status = add_inventory_item(data)
                
                if add_status == 201:
                    print("\n  Added to inventory!")
                    display_item(result)
                else:
                    print("  Error: Could not add to inventory.")
        
        elif status == 404:
            print("  Product not found.")
        else:
            print("  Error: Could not search API.")
    
    else:
        print("  Invalid choice.")


# ============================================
# MAIN LOOP
# ============================================

def main():
    """Main application loop"""
    print("\n  Connecting to Inventory API...")
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code != 200:
            print("  Error: Could not connect to server.")
            return
        print("  Connected successfully!")
    except:
        print("  Error: Server not running. Start it with 'python3 server/app.py'")
        return
    
    # Main menu loop
    while True:
        display_menu()
        choice = input("Enter choice (1-7): ").strip()
        
        if choice == "1":
            action_view_all()
        elif choice == "2":
            action_view_single()
        elif choice == "3":
            action_add_manual()
        elif choice == "4":
            action_update()
        elif choice == "5":
            action_delete()
        elif choice == "6":
            action_search_api()
        elif choice == "7":
            print("\n  Goodbye!\n")
            break
        else:
            print("\n  Invalid choice. Please enter 1-7.")


# Run the CLI
if __name__ == "__main__":
    main()