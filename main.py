from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field, field_validator


app = FastAPI(
    title="NaijaChop API",
    description="In-memory REST API for NaijaChop meals and customer orders.",
    version="1.0.0",
)


class MealCreate(BaseModel):
    name: str = Field(min_length=2)
    description: str
    price: float = Field(gt=0)
    category: str = Field(min_length=1)
    is_available: bool

    @field_validator("name", "description", "category")
    @classmethod
    def non_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class MealUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    category: Optional[str] = None
    is_available: Optional[bool] = None

    @field_validator("name", "description", "category")
    @classmethod
    def non_empty_optional(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value

    @field_validator("name")
    @classmethod
    def name_minimum_length(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and len(value) < 2:
            raise ValueError("meal name must contain at least 2 characters")
        return value


class MealResponse(BaseModel):
    id: int
    name: str
    description: str
    price: float
    category: str
    is_available: bool


class Customer(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    phone: str = Field(min_length=1)

    @field_validator("name", "phone")
    @classmethod
    def non_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class DeliveryAddress(BaseModel):
    street: str = Field(min_length=1)
    city: str = Field(min_length=1)
    state: str = Field(min_length=1)

    @field_validator("street", "city", "state")
    @classmethod
    def non_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class OrderedMeal(BaseModel):
    meal_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal] = Field(min_length=1)
    payment_method: str = Field(min_length=1)

    @field_validator("payment_method")
    @classmethod
    def payment_method_non_empty(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class OrderUpdate(BaseModel):
    customer: Optional[Customer] = None
    delivery_address: Optional[DeliveryAddress] = None
    items: Optional[list[OrderedMeal]] = Field(default=None, min_length=1)
    payment_method: Optional[str] = None
    status: Optional[Literal["pending", "processing", "completed", "cancelled"]] = None

    @field_validator("payment_method")
    @classmethod
    def payment_method_optional(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("must not be empty")
        return value


class OrderResponse(BaseModel):
    order_id: int
    customer: Customer
    delivery_address: DeliveryAddress
    items: list[OrderedMeal]
    total_amount: float
    payment_method: str
    status: Literal["pending", "processing", "completed", "cancelled"]


# In-memory storage. No database or persistent backing store is used.
meals: list[dict] = [
    {
        "id": 1,
        "name": "Jollof Rice",
        "description": "Smoky Nigerian jollof rice",
        "price": 2500.0,
        "category": "local",
        "is_available": True,
    },
    {
        "id": 2,
        "name": "Chicken and Chips",
        "description": "Grilled chicken with crispy fries",
        "price": 3500.0,
        "category": "continental",
        "is_available": True,
    },
]
orders: list[dict] = []
next_meal_id = 3
next_order_id = 1


def find_meal(meal_id: int) -> dict:
    return next((meal for meal in meals if meal["id"] == meal_id), None)


def find_order(order_id: int) -> dict:
    return next((order for order in orders if order["order_id"] == order_id), None)


def calculate_order_total(items: list[OrderedMeal]) -> float:
    total = 0.0
    for item in items:
        meal = find_meal(item.meal_id)
        if meal is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Meal with id {item.meal_id} does not exist.",
            )
        if not meal["is_available"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'Meal "{meal["name"]}" is currently unavailable.',
            )
        total += meal["price"] * item.quantity
    return round(total, 2)


@app.get("/")
def welcome() -> dict:
    return {"message": "Welcome to NaijaChop API"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/meals", response_model=list[MealResponse])
def get_meals(
    category: Optional[str] = Query(default=None),
    is_available: Optional[bool] = Query(default=None),
    search: Optional[str] = Query(default=None),
) -> list[dict]:
    result = meals.copy()
    if category is not None:
        result = [
            meal for meal in result
            if meal["category"].lower() == category.lower()
        ]
    if is_available is not None:
        result = [
            meal for meal in result
            if meal["is_available"] == is_available
        ]
    if search is not None:
        search_lower = search.lower()
        result = [
            meal for meal in result
            if search_lower in meal["name"].lower()
        ]
    return result


@app.get("/meals/{meal_id}", response_model=MealResponse)
def get_meal(meal_id: int) -> dict:
    meal = find_meal(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Meal not found.")
    return meal


@app.post("/meals", response_model=MealResponse, status_code=status.HTTP_201_CREATED)
def create_meal(payload: MealCreate) -> dict:
    global next_meal_id
    meal = {"id": next_meal_id, **payload.model_dump()}
    next_meal_id += 1
    meals.append(meal)
    return meal


@app.put("/meals/{meal_id}", response_model=MealResponse)
def update_meal(meal_id: int, payload: MealUpdate) -> dict:
    meal = find_meal(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Meal not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        meal[field] = value
    return meal


@app.delete("/meals/{meal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meal(meal_id: int) -> None:
    meal = find_meal(meal_id)
    if meal is None:
        raise HTTPException(status_code=404, detail="Meal not found.")
    meals.remove(meal)


@app.get("/orders", response_model=list[OrderResponse])
def get_orders(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    customer_email: Optional[str] = Query(default=None),
) -> list[dict]:
    result = orders.copy()
    if status_filter is not None:
        result = [
            order for order in result
            if order["status"].lower() == status_filter.lower()
        ]
    if customer_email is not None:
        result = [
            order for order in result
            if order["customer"]["email"].lower() == customer_email.lower()
        ]
    return result


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: int) -> dict:
    order = find_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return order


@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate) -> dict:
    global next_order_id
    total = calculate_order_total(payload.items)
    order = {
        "order_id": next_order_id,
        "customer": payload.customer.model_dump(),
        "delivery_address": payload.delivery_address.model_dump(),
        "items": [item.model_dump() for item in payload.items],
        "total_amount": total,
        "payment_method": payload.payment_method,
        "status": "pending",
    }
    next_order_id += 1
    orders.append(order)
    return order


@app.put("/orders/{order_id}", response_model=OrderResponse)
def update_order(order_id: int, payload: OrderUpdate) -> dict:
    order = find_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")

    updates = payload.model_dump(exclude_unset=True)
    if "customer" in updates:
        order["customer"] = updates["customer"]
    if "delivery_address" in updates:
        order["delivery_address"] = updates["delivery_address"]
    if "payment_method" in updates:
        order["payment_method"] = updates["payment_method"]
    if "status" in updates:
        order["status"] = updates["status"]
    if "items" in updates:
        items = [OrderedMeal.model_validate(item) for item in updates["items"]]
        order["items"] = [item.model_dump() for item in items]
        order["total_amount"] = calculate_order_total(items)

    return order


@app.delete("/orders/{order_id}", response_model=OrderResponse)
def cancel_order(order_id: int) -> dict:
    order = find_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    order["status"] = "cancelled"
    return order
