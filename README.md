# Inventory Management System

A Flask-based REST API with CLI interface for managing inventory. Integrates with OpenFoodFacts API to fetch product details by barcode or name.

---

## Features

- Full CRUD operations for inventory management
- OpenFoodFacts API integration (search by name or barcode)
- Interactive CLI for easy interaction
- 25 automated tests with pytest

---

## Project Structure
```
inventory-management/
├── server/
│   ├── app.py          # Flask API with all routes
│   └── data.py         # Mock database (15 sample items)
├── client/
│   └── cli.py          # Interactive CLI interface
├── testing/
│   └── app_test.py     # pytest test suite
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## Installation & Setup

### 1. Clone the repository
```bash
git clone 
cd inventory-management
```

### 2. Install dependencies
```bash
pip3 install flask flask-cors requests pytest
```

Or use requirements.txt:
```bash
pip3 install -r requirements.txt
```

### 3. Start the Flask server
```bash
cd server
python3 app.py
```

Server runs at: `http://localhost:5555`

### 4. Run the CLI (in a separate terminal)
```bash
cd client
python3 cli.py
```

---

## API Endpoints

### Base URL: `http://localhost:5555`

| Method | Endpoint | Description | Status Codes |
|--------|----------|-------------|--------------|
| GET | `/` | Welcome message | 200 |
| GET | `/inventory` | Get all items | 200 |
| GET | `/inventory/<id>` | Get single item | 200, 404 |
| POST | `/inventory` | Add new item | 201, 400 |
| PATCH | `/inventory/<id>` | Update item | 200, 404 |
| DELETE | `/inventory/<id>` | Delete item | 204, 404 |
| GET | `/api/search/name/<term>` | Search OpenFoodFacts by name | 200, 404, 500 |
| GET | `/api/search/barcode/<code>` | Search OpenFoodFacts by barcode | 200, 404 |

---

## API Usage Examples

### Get all inventory
```bash
curl http://localhost:5555/inventory
```

### Get single item
```bash
curl http://localhost:5555/inventory/1
```

### Add new item
```bash
curl -X POST http://localhost:5555/inventory \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Oat Milk", "brands": "Oatly", "barcode": "123456", "category": "beverages"}'
```

### Update item
```bash
curl -X PATCH http://localhost:5555/inventory/1 \
  -H "Content-Type: application/json" \
  -d '{"product_name": "Updated Name"}'
```

### Delete item
```bash
curl -X DELETE http://localhost:5555/inventory/1
```

### Search OpenFoodFacts by name
```bash
curl http://localhost:5555/api/search/name/chocolate
```

### Search OpenFoodFacts by barcode
```bash
curl http://localhost:5555/api/search/barcode/3017620422003
```

---

## CLI Usage

Start the CLI:
```bash
cd client
python3 cli.py
```

### Menu Options
```
=============================================
       INVENTORY MANAGEMENT SYSTEM
=============================================
1. View all inventory
2. View single item
3. Add new item (manual)
4. Update item
5. Delete item
6. Search OpenFoodFacts API
7. Exit
=============================================
```

### Example: Search and Add from OpenFoodFacts

1. Select option `6` (Search OpenFoodFacts API)
2. Select option `1` (Search by name)
3. Enter product name: `Peanut Butter Cup Chocolate Bar`
4. View results
5. Enter number to add to inventory

---

## Testing

Run all tests:
```bash
python3 -m pytest testing/app_test.py -v
```

### Test Categories

| Category | Tests |
|----------|-------|
| Welcome Route | 1 |
| GET All Inventory | 2 |
| GET Single Item | 3 |
| POST Inventory | 5 |
| PATCH Inventory | 4 |
| DELETE Inventory | 3 |
| API Search | 6 |
| Integration | 1 |
| **Total** | **25** |

---

## Item Schema
```json
{
  "id": 1,
  "product_name": "Organic Almond Milk",
  "brands": "Silk",
  "barcode": "0025293001220",
  "category": "beverages"
}
```

### Categories

- `beverages`
- `snacks`
- `food`
- `uncategorized`

---

## Technologies Used

- **Python 3**
- **Flask** - REST API framework
- **Flask-CORS** - Cross-origin resource sharing
- **Requests** - HTTP library for API calls
- **pytest** - Testing framework
- **OpenFoodFacts API** - External product database

---

## Notes

- Data is stored in memory and resets when server restarts
- OpenFoodFacts API requires internet connection
- Server runs on port 5555 by default