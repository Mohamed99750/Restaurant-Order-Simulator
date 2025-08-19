# FoodDash Order Processing System - Take-Home Assessment

Welcome to the FoodDash take-home assessment for Senior Python Developer candidates. This project simulates a food delivery order processing system that requires debugging, enhancement, and integration work.

## Project Overview

You've inherited a partially completed food delivery system with several issues that need to be addressed. The system consists of:

- A FastAPI web application with order management endpoints
- An event simulator that generates real-time delivery events
- A SQLite database with restaurants, menus, and orders
- Several intentional bugs and incomplete features

## Your Tasks

### Task 1: Bug Squashing & Refactoring (Required)

The codebase contains several critical bugs that need to be identified and fixed:

1. **Race Condition in Restaurant Status Updates**: The `update_restaurant_status` function in `app/database.py` has a concurrency issue.
2. **Incorrect Order Total Calculation**: Order totals are not calculated correctly when creating new orders.
3. **N+1 Query Problem**: The `get_order_with_items` function makes inefficient database queries.

For each bug:
- Identify the root cause
- Implement a proper fix
- Write unit tests that prove the bug existed and is now resolved
- Refactor the code to follow best practices

### Task 2: System Integration & Enhancement (Required)

Modify the application to consume events from the `event_simulator.py`:

1. Create a mechanism to ingest events (e.g., a management command or background worker)
2. Implement proper handling for `RESTAURANT_STATUS_UPDATE` events:
   - Parse the event data
   - Update the restaurant status in the database
   - Ensure the solution is resilient to failures

### Task 3: AI-Powered Order Creation Feature (Required)

Implement a new service that processes natural language order requests:

1. Handle `NEW_ORDER_RECEIVED` events containing messages like:
   ```
   "Hi, I'd like to order 2 pepperoni pizzas and a diet coke from Pizza Palace"
   ```

2. Use a Generative AI API (e.g., Google Gemini, OpenAI, or Anthropic) to:
   - Extract structured information (restaurant, items, quantities)
   - Validate against the database
   - Create the order if valid

3. Handle edge cases:
   - Invalid restaurant names
   - Items not on the menu
   - Ambiguous requests
   - API failures

### Task 4: Production Readiness (Required)

1. **Containerization**: Create a `Dockerfile` for the application
2. **Testing**: Write comprehensive tests for your new features
3. **Documentation**: Update this README with:
   - How to set up and run your solution
   - Any new dependencies or configuration needed
   - API documentation for new endpoints

## Setup Instructions

### Prerequisites

- Python 3.9+
- SQLite3
- (Optional) Docker for containerization

### Initial Setup

1. Clone this repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Initialize the database:
   ```bash
   cd database
   python init_db.py
   cd ..
   ```

5. Run the application:
   ```bash
   uvicorn app.main:app --reload
   ```

6. In a separate terminal, run the event simulator:
   ```bash
   python event_simulator.py
   ```

### API Endpoints

- `GET /` - Root endpoint
- `GET /restaurants/{restaurant_id}` - Get restaurant details
- `GET /restaurants/{restaurant_id}/menu` - Get restaurant menu
- `POST /orders` - Create a new order
- `GET /orders/{order_id}` - Get order details
- `PUT /restaurants/status` - Update restaurant status
- `POST /events/process` - Process incoming events (to be implemented)

## Deliverables

1. **Code**: All your changes in a Git repository
2. **DECISIONS.md**: A detailed document explaining:
   - Your debugging process and findings
   - Architectural decisions and trade-offs
   - How you used AI tools in your development
   - Alternative approaches you considered
   - Any assumptions you made
3. **Updated README**: With instructions for running your solution
4. **Tests**: Unit and integration tests for your changes
5. **Dockerfile**: For containerizing the application

## Important: The DECISIONS.md File

This is the most critical deliverable. It should include:

### Debugging Process
- How you identified each bug
- Your approach to fixing them
- Why you chose specific solutions

### Architecture & Design Decisions
- How you designed the event processing system
- Your approach to the AI integration
- Error handling and resilience strategies
- Performance considerations

### AI Tool Usage
- Which AI assistants you used and for what purposes
- How you validated and refined AI-generated code
- Examples of prompts that were particularly helpful

### Trade-offs & Alternatives
- Different approaches you considered
- Why you chose your final implementation
- Potential improvements for the future

## Evaluation Criteria

Your submission will be evaluated on:

1. **Functionality (40%)**
   - All bugs properly fixed
   - Features work as specified
   - Proper error handling

2. **Architecture & Design (30%)**
   - Clean, maintainable code structure
   - Appropriate design patterns
   - Scalability considerations

3. **Code Quality & Testing (30%)**
   - Readable, well-organized code
   - Comprehensive test coverage
   - Clear documentation

## Time Expectation

This assessment is designed to take 3-5 days of part-time work. Focus on demonstrating senior-level thinking rather than implementing every possible feature.

## Questions?

For clarification questions only (not implementation help), please email: ahmed.khalid@smartvision-me.com

Good luck!