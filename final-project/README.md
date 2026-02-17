# RestoSim
#### Video Demo: https://youtu.be/tqH1lQ63yao
#### Description:
RestoSim is a restaurant order simulation that models the workflow between customers, waitstaff, and the kitchen. The project focuses on realistic queue timing, visibility into order status changes, and an easy way to explore the flow without logging in. The goal is to show how orders move through a system, how kitchens prioritize work, and how the front-of-house experience can improve when data is shared across roles.

RestoSim supports both dine-in and takeout flows. Dine-in orders are tied to table numbers and can be tracked for occupancy and turnover. Takeout orders are handled as a pickup queue with status updates for each order. The kitchen view acts like a live queue where staff can see pending orders, cook times, and status changes. The simulation is designed to reflect a small restaurant or a classroom learning scenario where students can visualize throughput and bottlenecks without managing user accounts.

Key features include a menu view, open access to all simulation screens (no login required), and order tracking from submission to completion. Orders can be added from the menu and removed from the orders or kitchen views, which makes it easy to demonstrate the full workflow in a short demo. The system is built with Flask and SQLite so that the project stays lightweight and easy to run in a CS50 Codespace. The database persists menu items, orders, and order line items. Basic validation ensures users cannot submit empty or invalid entries, and inventory limits can be enforced by marking items unavailable.

Files and directories:
- app.py: The main Flask application with routes and database initialization.
- helpers.py: Helper utilities for shared logic.
- database.db: SQLite database for menu items, orders, and order items.
- templates/: HTML templates for pages such as menu, orders, and kitchen.
- static/: CSS and JavaScript assets for layout and simple UI behavior.

Design choices:
Flask was chosen for its simplicity and clarity, which keeps the logic readable and easy to explain in a final project. SQLite was selected because it is portable, requires no separate server, and is perfect for a small-scale simulation. The queue simulation is implemented through status updates and timing fields so that kitchen progress can be modeled without complex infrastructure.

AI citation:
AI tools were used for guidance and planning. Any AI-assisted code in the implementation will be marked with comments in the source files as required by the course policy.

How to run:
1. Install requirements: pip install -r requirements.txt
2. Run the app: python app.py
3. Open the browser: http://127.0.0.1:5000

How to use:
1. Go to Menu and create an order by selecting an item and quantity.
2. View the order in Orders and Kitchen to see the queue.
3. Remove an order from Orders or Kitchen to simulate cancellation.

Planned improvements:
- Add a full cart and checkout flow for dine-in and takeout orders.
- Add prep time estimates and automatic status progression.
- Add admin analytics for revenue, popular items, and table turnover.
