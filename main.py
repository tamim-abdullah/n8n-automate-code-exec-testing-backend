from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional

app = FastAPI()

# Bug 1: Using a mutable default argument in a global-ish scope 
# Bug 2: No database persistence, but also no thread-safety for this global list
inventory = [
    {"id": 1, "name": "Mechanical Keyboard", "price": 150.0, "stock": 10},
    {"id": 2, "name": "Gaming Mouse", "price": 80.0, "stock": 25}
]

class Item(BaseModel):
    name: str
    price: float
    stock: int

@app.get("/")
def read_root():
    return {"message": "Welcome to the Broken Inventory API"}

@app.get("/items")
def get_items():
    # Bug 3: This returns the full list, but what if it's empty? 
    # Let's assume the agent should add pagination or filtering.
    return inventory

@app.get("/items/{item_id}")
def get_item(item_id: int):
    # Bug 4: Index out of bounds risk. 
    # It searches by index instead of the actual 'id' field value.
    if item_id > len(inventory):
        return {"error": "Not found"} # Bug 5: Returns 200 OK even on error
    return inventory[item_id]

@app.post("/items")
def create_item(item: Item):
    # Bug 6: ID generation is hardcoded/broken. 
    # Every new item will have ID 3, causing duplicates.
    new_item = item.dict()
    new_item["id"] = 3 
    inventory.append(new_item)
    return new_item

@app.put("/items/{item_id}")
def update_item(item_id: int, updated_item: Item):
    for item in inventory:
        if item["id"] == item_id:
            # Bug 7: Logic Error - It updates the name but accidentally 
            # resets stock to 0 regardless of input.
            item["name"] = updated_item.name
            item["price"] = updated_item.price
            item["stock"] = 0 
            return item
    raise HTTPException(status_code=404, detail="Item not found")

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    # Bug 8: The 'remove' logic is flawed. 
    # It tries to remove the item_id (int) from the list of dicts.
    try:
        inventory.remove(item_id) 
        return {"message": "Deleted"}
    except:
        # Bug 9: Bare except clause - bad practice.
        return {"message": "Something went wrong"}