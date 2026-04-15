from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import json
import os
from datetime import datetime

# Import agent - but handle if it fails
try:
    from agent import run_agent
except ImportError:
    print("⚠️ Agent import failed, using fallback")
    def run_agent():
        return "[ALERT]: Agent running in fallback mode\n[STAFF]: All good\n[MENU]: No changes\n[REASONING]: System operational"

app = FastAPI(title="KitcheneX AI")

# Enable CORS for all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Path to data files
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def load_json(filename):
    """Helper to load JSON files safely"""
    try:
        with open(os.path.join(DATA_DIR, filename), "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"error": f"{filename} not found"}

def save_json(filename, data):
    """Helper to save JSON files"""
    with open(os.path.join(DATA_DIR, filename), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

@app.get("/")
def root():
    return {
        "message": "🍳 KitcheneX AI is running!",
        "status": "active",
        "endpoints": {
            "dashboard": "/dashboard",
            "api": "/api/run-agent, /api/inventory, /api/bookings, /api/staff"
        }
    }

@app.get("/dashboard")
async def serve_dashboard():
    """Serve the dashboard HTML file"""
    dashboard_path = os.path.join(os.path.dirname(__file__), "dashboard.html")
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    else:
        return JSONResponse(
            status_code=404,
            content={"error": "dashboard.html not found. Please create it in the backend folder."}
        )

@app.get("/api/run-agent")
def api_run_agent():
    """Run the AI agent"""
    try:
        result = run_agent()
        return {
            "success": True,
            "decision": result,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return {
            "success": False, 
            "error": str(e),
            "decision": "[ALERT]: System running in fallback mode\n[STAFF]: Check configuration\n[MENU]: No changes\n[REASONING]: Using safe mode"
        }

@app.get("/api/inventory")
def get_inventory():
    """Get current inventory"""
    data = load_json("inventory.json")
    if "error" in data:
        # Return default inventory if file missing
        return {
            "items": [
                {"name": "Tomatoes", "quantity": 2, "threshold": 5, "expiry_hours": 20},
                {"name": "Chicken", "quantity": 10, "threshold": 8, "expiry_hours": 48},
                {"name": "Mushrooms", "quantity": 5, "threshold": 2, "expiry_hours": 12},
                {"name": "Onions", "quantity": 1, "threshold": 3, "expiry_hours": 72},
                {"name": "Butter", "quantity": 0.5, "threshold": 2, "expiry_hours": 120}
            ]
        }
    return data

@app.get("/api/bookings")
def get_bookings():
    """Get today's bookings"""
    data = load_json("bookings.json")
    if "error" in data:
        return {
            "date": "2025-04-15",
            "total_covers": 85,
            "peak_time": "19:30",
            "day": "Friday"
        }
    return data

@app.get("/api/staff")
def get_staff():
    """Get staff status"""
    data = load_json("staff.json")
    if "error" in data:
        return {
            "staff": [
                {"name": "Ravi", "role": "grill", "present": True},
                {"name": "Meena", "role": "salad", "present": True},
                {"name": "Kumar", "role": "grill", "present": True},
                {"name": "Priya", "role": "sauce", "present": False}
            ]
        }
    return data

@app.post("/api/emergency")
def create_emergency():
    """Create emergency situation for demo"""
    try:
        inv = load_json("inventory.json")
        if "error" in inv:
            inv = {"items": []}
        
        # Find and update items
        for item in inv.get("items", []):
            if item["name"] == "Tomatoes":
                item["quantity"] = 0
            elif item["name"] == "Mushrooms":
                item["expiry_hours"] = 1
            elif item["name"] == "Butter":
                item["quantity"] = 0
        
        save_json("inventory.json", inv)
        
        return {
            "message": "🔥 EMERGENCY CREATED!",
            "details": "Tomatoes: 0kg, Butter: 0kg, Mushrooms expiring in 1 hour!",
            "status": "critical"
        }
    except Exception as e:
        return {"error": str(e)}

@app.post("/api/reset")
def reset_inventory():
    """Reset inventory to normal"""
    default_inventory = {
        "items": [
            {"name": "Tomatoes", "quantity": 2, "threshold": 5, "expiry_hours": 20},
            {"name": "Chicken", "quantity": 10, "threshold": 8, "expiry_hours": 48},
            {"name": "Mushrooms", "quantity": 5, "threshold": 2, "expiry_hours": 12},
            {"name": "Onions", "quantity": 1, "threshold": 3, "expiry_hours": 72},
            {"name": "Butter", "quantity": 0.5, "threshold": 2, "expiry_hours": 120}
        ]
    }
    save_json("inventory.json", default_inventory)
    return {"message": "✅ Inventory reset to normal"}

if __name__ == "__main__":
    import uvicorn
    print("=" * 50)
    print("🍳 KitcheneX AI Server Starting...")
    print("=" * 50)
    print("📍 Dashboard: http://localhost:8000/dashboard")
    print("📍 API: http://localhost:8000")
    print("=" * 50)
    uvicorn.run(app, host="127.0.0.1", port=8000)