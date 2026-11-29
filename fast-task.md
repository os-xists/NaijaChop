# Task: Build a Food Ordering REST API with FastAPI

## Project Description

Build a REST API for a food business called **NaijaChop**. The API should allow users to manage meals and customer orders.

Users should be able to create, retrieve, update, filter and delete meals. They should also be able to place food orders, retrieve order information, update existing orders and cancel orders.

All data must be stored in Python lists and dictionaries (in-memory storage).

**Important:** Do not use any database.

## 1. Required Endpoints

### A. General Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Return a welcome message. |
| GET | `/health` | Return the API status. |

### B. Meal Management Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/meals` | Retrieve all meals. |
| GET | `/meals/{meal_id}` | Retrieve a specific meal by its ID. |
| POST | `/meals` | Add a new meal. |
| PUT | `/meals/{meal_id}` | Update an existing meal. |
| DELETE | `/meals/{meal_id}` | Delete a meal. |

### C. Order Management Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/orders` | Retrieve all customer orders. |
| GET | `/orders/{order_id}` | Retrieve a specific order by its ID. |
| POST | `/orders` | Place a new food order. |
| PUT | `/orders/{order_id}` | Update an existing order. |
| DELETE | `/orders/{order_id}` | Cancel an existing order. |

## 2. Meal Data Structure

Each meal should contain the following information:

- `id`: Unique meal identifier.
- `name`: Name of the meal.
- `description`: Short description of the meal.
- `price`: Price of the meal.
- `category`: Meal category (e.g. local, continental, snacks).
- `is_available`: Whether the meal is currently available.

## 3. Order Data Structure

Each order should contain the following information:

- `order_id`: Unique order identifier.
- `customer`: Customer information.
- `delivery_address`: Customer's delivery address.
- `items`: List of meals included in the order.
- `total_amount`: Total cost of the order.
- `payment_method`: Payment method (e.g. cash, bank transfer).
- `status`: Current order status (e.g. pending, processing, completed, cancelled).

### Customer Information

Each customer should have:

- `name`
- `email`
- `phone`

### Delivery Address

Each delivery address should have:

- `street`
- `city`
- `state`

### Ordered Meal Information

Each item in an order should contain:

- `meal_id`: ID of the selected meal.
- `quantity`: Number of portions ordered.

## 4. Query Parameters

Implement optional query parameters for filtering and searching.

### Meals Endpoint (`GET /meals`)

Support the following:

- `category`: Filter meals by category.
- `is_available`: Filter meals by availability.
- `search`: Search meals by name.

### Orders Endpoint (`GET /orders`)

Support the following:

- `status`: Filter orders by their current status.
- `customer_email`: Retrieve orders belonging to a particular customer.

## 5. Pydantic Requirements

Create appropriate Pydantic models for handling meal creation, updates, responses and orders.

Your models should include:

- Meal creation and update models.
- Customer information model.
- Delivery address model.
- Ordered meal model.
- Order creation and update models.
- Order response model.

Use nested Pydantic models when defining customer information, delivery addresses and ordered meals within an order.

### Field Validation

Implement suitable validation rules, including:

- Meal names must contain at least 2 characters.
- Meal prices must be greater than zero.
- Meal descriptions should not be empty.
- Meal availability must be a boolean.
- Customer names must not be empty.
- Customer email addresses must be valid.
- Ordered meal quantities must be greater than zero.

## 6. Business Logic Requirements

Your API should implement the following rules:

1. Every meal and order must have a unique ID.
2. Customers can only order meals that exist and are available.
3. An order must contain at least one meal.
4. The total amount of an order should be calculated based on the prices and quantities of the selected meals.
5. Orders should have a default status of `pending`.
6. When an order is cancelled, its status should be updated to `cancelled`.
7. Customers should not be able to order unavailable meals.

## 7. Error Handling

Your API should:

- Return `404 Not Found` when a meal or order does not exist.
- Return appropriate HTTP status codes for successful operations.
- Reject invalid request data using Pydantic validation.
- Return meaningful error messages when a customer attempts to order an unavailable or non-existent meal.
- Handle attempts to update or delete records that do not exist.

## 8. Technical Requirements

- Use FastAPI to build the API.
- Use Pydantic for request validation and response models.
- Use Python lists and dictionaries for in-memory storage.
- Implement GET, POST, PUT and DELETE operations.
- Use path parameters and query parameters appropriately.
- Use nested Pydantic models where necessary.
- Use HTTPException or appropriate response handling for errors.
- Organise your code properly and use meaningful variable and function names.

**Important:** Do not use MySQL, SQLite, MongoDB or any other database.

## 9. Submission Requirements

Submit your completed project with:

- Your Python source code (`main.py`).
- A `requirements.txt` file.
- Screenshots showing your endpoints tested successfully using Swagger UI or Postman.

Ensure that all required endpoints work correctly before submission.