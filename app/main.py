"""
FoodDash API - Main application file with intentional bugs for assessment.
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from typing import List, Dict, Any
import asyncio
from concurrent.futures import ThreadPoolExecutor

from .models import (
    Restaurant, MenuItem, Order, OrderCreate, 
    RestaurantStatusUpdate, EventData
)
from .database import (
    get_restaurant_by_id, get_menu_items_by_restaurant,
    update_restaurant_status, create_order, get_order_with_items,
    update_menu_item_inventory
)

app = FastAPI(title="FoodDash API", version="1.0.0")

# Thread pool for concurrent operations
executor = ThreadPoolExecutor(max_workers=4)

@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Welcome to FoodDash API", "version": "1.0.0"}

@app.get("/restaurants/{restaurant_id}", response_model=Restaurant)
async def get_restaurant(restaurant_id: int):
    """Get restaurant details by ID."""
    restaurant = get_restaurant_by_id(restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    return restaurant

@app.get("/restaurants/{restaurant_id}/menu", response_model=List[MenuItem])
async def get_restaurant_menu(restaurant_id: int):
    """Get menu items for a restaurant."""
    items = get_menu_items_by_restaurant(restaurant_id)
    return items

@app.post("/orders", response_model=Dict[str, Any])
async def create_new_order(order: OrderCreate, background_tasks: BackgroundTasks):
    """
    Create a new order.
    BUG: Price calculation is incorrect (doesn't multiply by quantity).
    """
    # Validate restaurant exists
    restaurant = get_restaurant_by_id(order.restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Prepare items with prices
    items_with_prices = []
    for item in order.items:
        menu_items = get_menu_items_by_restaurant(order.restaurant_id)
        menu_item = next((m for m in menu_items if m['id'] == item.menu_item_id), None)
        
        if not menu_item:
            raise HTTPException(
                status_code=404, 
                detail=f"Menu item {item.menu_item_id} not found"
            )
        
        items_with_prices.append({
            'menu_item_id': item.menu_item_id,
            'quantity': item.quantity,
            'unit_price': menu_item['price'],
            'special_instructions': item.special_instructions
        })
        
        # Update inventory in background (race condition possible)
        background_tasks.add_task(
            update_menu_item_inventory, 
            item.menu_item_id, 
            item.quantity
        )
    
    # Create order (with buggy price calculation)
    order_id = create_order(order.user_id, order.restaurant_id, items_with_prices)
    
    if not order_id:
        raise HTTPException(status_code=500, detail="Failed to create order")
    
    return {"order_id": order_id, "message": "Order created successfully"}

@app.get("/orders/{order_id}", response_model=Order)
async def get_order(order_id: int):
    """
    Get order details with items.
    BUG: Uses N+1 queries to fetch order items.
    """
    order = get_order_with_items(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@app.put("/restaurants/status")
async def update_restaurant_status_endpoint(update: RestaurantStatusUpdate):
    """
    Update restaurant status.
    BUG: Race condition when multiple updates happen simultaneously.
    """
    # Simulate concurrent updates to demonstrate race condition
    loop = asyncio.get_event_loop()
    
    # Run the update in a thread (simulating concurrent access)
    result = await loop.run_in_executor(
        executor,
        update_restaurant_status,
        update.restaurant_id,
        update.status
    )
    
    if not result:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    return {"message": "Status updated successfully"}

@app.post("/events/process")
async def process_event(event: EventData):
    """
    Process incoming events from the event simulator.
    This endpoint is a placeholder for candidates to implement.
    """
    return {
        "message": "Event received",
        "event_type": event.event_type,
        "status": "not_implemented"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)