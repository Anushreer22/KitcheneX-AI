import json
import os
from datetime import datetime

def load_data():
    """Load data from JSON files"""
    data_dir = os.path.dirname(__file__)
    
    with open(os.path.join(data_dir, "data", "inventory.json"), "r") as f:
        inventory = json.load(f)
    with open(os.path.join(data_dir, "data", "bookings.json"), "r") as f:
        bookings = json.load(f)
    with open(os.path.join(data_dir, "data", "staff.json"), "r") as f:
        staff = json.load(f)
    return inventory, bookings, staff

def run_agent():
    """Run the KitcheneX AI agent"""
    try:
        inventory, bookings, staff = load_data()
    except:
        # Fallback if files missing
        return """[ALERT]: CRITICAL - Data files missing. Please ensure inventory.json, bookings.json, staff.json exist in /data folder.

[STAFF]: Cannot analyze - data unavailable

[MENU]: No changes

[REASONING]: System cannot find data files. Check that data folder exists with required JSON files."""
    
    # Find issues
    low_stock = []
    expiring = []
    
    for item in inventory.get("items", []):
        if item.get("quantity", 0) < item.get("threshold", 0):
            low_stock.append(f"{item['name']}: {item['quantity']}kg (need {item['threshold']}kg)")
        if item.get("expiry_hours", 999) < 24:
            expiring.append(f"{item['name']} (expires in {item['expiry_hours']}h)")
    
    absent_staff = [s["name"] for s in staff.get("staff", []) if not s.get("present", False)]
    
    # Build response
    response = []
    
    # ALERT section
    if low_stock:
        response.append(f"[ALERT]: CRITICAL - {', '.join(low_stock[:3])}. Immediate restocking required.")
    else:
        response.append("[ALERT]: No critical inventory issues detected")
    
    # STAFF section
    if absent_staff:
        response.append(f"[STAFF]: {', '.join(absent_staff)} absent. Reassign tasks to certified backup staff.")
    else:
        response.append("[STAFF]: All staff present. No changes needed.")
    
    # MENU section
    menu_changes = []
    if expiring:
        menu_changes.append(f"Feature {expiring[0].split(' ')[0]} as today's special")
    if low_stock:
        menu_changes.append("Limit dishes using low-stock ingredients")
    if menu_changes:
        response.append(f"[MENU]: {' | '.join(menu_changes)}")
    else:
        response.append("[MENU]: No menu changes recommended")
    
    # REASONING
    reasoning = f"With {bookings.get('total_covers', 0)} covers on {bookings.get('day', 'today')}, "
    if low_stock:
        reasoning += f"critical shortages of {len(low_stock)} items require immediate action. "
    if expiring:
        reasoning += f"{len(expiring)} items expiring soon - use as specials to prevent waste. "
    if absent_staff:
        reasoning += f"Staff shortage requires task reassignment. "
    reasoning += "Taking these actions will ensure smooth kitchen operations."
    response.append(f"[REASONING]: {reasoning}")
    
    return "\n\n".join(response)

if __name__ == "__main__":
    print("=" * 60)
    print("🍳 KitcheneX AI - Autonomous Kitchen Manager")
    print("=" * 60)
    print("\n📊 Loading kitchen data...")
    print("🤖 Analyzing...\n")
    print("=" * 60)
    print(run_agent())
    print("=" * 60)