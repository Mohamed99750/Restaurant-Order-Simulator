#!/usr/bin/env python3
"""
FoodDash Event Simulator
Generates real-time events to simulate order processing system activity.
"""

import json
import random
import time
from datetime import datetime
from typing import Dict, Any

# Sample data for generating realistic events
RESTAURANTS = [
    {"id": 101, "name": "Pizza Palace"},
    {"id": 102, "name": "Burger Haven"},
    {"id": 103, "name": "Sushi Master"},
    {"id": 104, "name": "Taco Express"},
    {"id": 105, "name": "Mediterranean Delights"},
]

DRIVERS = [
    {"id": 201, "name": "John Driver"},
    {"id": 202, "name": "Sarah Wheeler"},
    {"id": 203, "name": "Mike Delivery"},
    {"id": 204, "name": "Anna Speed"},
]

# Natural language order templates
ORDER_TEMPLATES = [
    "Hi, I'd like to order {items} from '{restaurant}'.",
    "Can I get {items} delivered from {restaurant}?",
    "I want to order {items} from {restaurant} please",
    "Order for delivery: {items} from {restaurant}",
    "{items} from {restaurant} for delivery please!",
]

FOOD_ITEMS = {
    "Pizza Palace": [
        "pepperoni pizza", "margherita pizza", "cheese pizza", 
        "veggie pizza", "hawaiian pizza", "garlic bread", "caesar salad"
    ],
    "Burger Haven": [
        "classic burger", "cheeseburger", "bacon burger", 
        "veggie burger", "fries", "onion rings", "milkshake"
    ],
    "Sushi Master": [
        "california roll", "salmon sashimi", "tuna roll", 
        "tempura roll", "miso soup", "edamame", "green tea"
    ],
    "Taco Express": [
        "beef taco", "chicken taco", "fish taco", 
        "veggie taco", "burrito", "nachos", "guacamole"
    ],
    "Mediterranean Delights": [
        "chicken shawarma", "falafel wrap", "hummus plate", 
        "greek salad", "baklava", "tzatziki", "pita bread"
    ],
}

DRINKS = ["coke", "diet coke", "sprite", "water", "juice", "iced tea"]

def generate_order_text() -> str:
    """Generate a natural language order request."""
    restaurant = random.choice(RESTAURANTS)
    restaurant_name = restaurant["name"]
    
    # Generate random items with quantities
    items = []
    num_items = random.randint(1, 4)
    
    for _ in range(num_items):
        quantity = random.randint(1, 3)
        item = random.choice(FOOD_ITEMS[restaurant_name])
        
        if quantity == 1:
            items.append(f"a {item}")
        else:
            items.append(f"{quantity} {item}s")
    
    # Maybe add a drink
    if random.random() > 0.5:
        drink = random.choice(DRINKS)
        items.append(f"a {drink}")
    
    items_text = ", ".join(items[:-1]) + f" and {items[-1]}" if len(items) > 1 else items[0]
    
    template = random.choice(ORDER_TEMPLATES)
    return template.format(items=items_text, restaurant=restaurant_name)

def generate_event() -> Dict[str, Any]:
    """Generate a random event."""
    event_types = [
        ("NEW_ORDER_RECEIVED", 0.5),
        ("RESTAURANT_STATUS_UPDATE", 0.3),
        ("DRIVER_LOCATION_UPDATE", 0.2),
    ]
    
    # Weighted random choice
    event_type = random.choices(
        [et[0] for et in event_types],
        weights=[et[1] for et in event_types]
    )[0]
    
    timestamp = datetime.now().isoformat()
    
    if event_type == "NEW_ORDER_RECEIVED":
        return {
            "event_type": event_type,
            "timestamp": timestamp,
            "data": {
                "message": generate_order_text(),
                "customer_id": random.randint(1000, 9999),
                "source": random.choice(["web", "mobile", "phone"]),
            }
        }
    
    elif event_type == "RESTAURANT_STATUS_UPDATE":
        restaurant = random.choice(RESTAURANTS)
        return {
            "event_type": event_type,
            "timestamp": timestamp,
            "data": {
                "restaurant_id": restaurant["id"],
                "restaurant_name": restaurant["name"],
                "status": random.choice(["accepting_orders", "busy", "closing_soon", "closed"]),
                "estimated_prep_time": random.randint(15, 45),
            }
        }
    
    elif event_type == "DRIVER_LOCATION_UPDATE":
        driver = random.choice(DRIVERS)
        return {
            "event_type": event_type,
            "timestamp": timestamp,
            "data": {
                "driver_id": driver["id"],
                "driver_name": driver["name"],
                "latitude": 37.7749 + random.uniform(-0.1, 0.1),
                "longitude": -122.4194 + random.uniform(-0.1, 0.1),
                "status": random.choice(["available", "en_route_to_restaurant", "at_restaurant", "delivering"]),
            }
        }

def main():
    """Main event generation loop."""
    print("Starting FoodDash Event Simulator...", file=sys.stderr)
    print("Events will be printed to stdout in JSON format.", file=sys.stderr)
    print("Press Ctrl+C to stop.\n", file=sys.stderr)
    
    try:
        while True:
            event = generate_event()
            print(json.dumps(event))
            
            # Random delay between events (1-5 seconds)
            time.sleep(random.uniform(1, 5))
            
    except KeyboardInterrupt:
        print("\nEvent simulator stopped.", file=sys.stderr)

if __name__ == "__main__":
    import sys
    main()