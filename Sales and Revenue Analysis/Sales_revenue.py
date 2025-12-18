import sqlite3

# ======= DATABASE SETUP =======
# Connect to SQLite database (it will create file 'sales.db')
conn = sqlite3.connect('sales.db')
cursor = conn.cursor()

# Create Products table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL,
    price REAL NOT NULL
)
''')

# Create Sales table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Sales (
    sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL,
    quantity_sold INTEGER NOT NULL,
    sale_date TEXT NOT NULL,
    FOREIGN KEY (product_id) REFERENCES Products(product_id)
)
''')

conn.commit()

# ======= FUNCTIONS =======

# Function to add a new product
def add_product():
    name = input("Enter Product Name: ")
    while True:
        try:
            price = float(input("Enter Price: "))
            if price < 0:
                print("Price cannot be negative.")
            else:
                break
        except:
            print("Invalid input. Enter a number.")
    cursor.execute("INSERT INTO Products (product_name, price) VALUES (?, ?)", (name, price))
    conn.commit()
    print("Product Added Successfully!\n")

# Function to record a sale
def record_sale():
    view_products()
    try:
        product_id = int(input("Enter Product ID: "))
        cursor.execute("SELECT * FROM Products WHERE product_id=?", (product_id,))
        product = cursor.fetchone()
        if not product:
            print("Product ID not found!\n")
            return
    except:
        print("Invalid input.\n")
        return

    while True:
        try:
            quantity = int(input("Enter Quantity Sold: "))
            if quantity <= 0:
                print("Quantity must be positive.")
            else:
                break
        except:
            print("Invalid input. Enter a number.")

    date = input("Enter Sale Date (YYYY-MM-DD): ")
    cursor.execute("INSERT INTO Sales (product_id, quantity_sold, sale_date) VALUES (?, ?, ?)",
                   (product_id, quantity, date))
    conn.commit()
    print("Sale Recorded Successfully!\n")

# Function to view all products
def view_products():
    cursor.execute("SELECT * FROM Products")
    products = cursor.fetchall()
    if not products:
        print("No products found.\n")
        return
    print("ID  Product Name      Price")
    for prod in products:
        print(f"{prod[0]}   {prod[1]}   {prod[2]}")
    print()

# Function to view all sales
def view_sales():
    cursor.execute('''
    SELECT Sales.sale_id, Products.product_name, Sales.quantity_sold, Sales.sale_date, (Products.price * Sales.quantity_sold) as total
    FROM Sales
    JOIN Products ON Sales.product_id = Products.product_id
    ''')
    sales = cursor.fetchall()
    if not sales:
        print("No sales found.\n")
        return
    print("Sale ID  Product Name   Quantity   Date         Total Amount")
    for s in sales:
        print(f"{s[0]}        {s[1]}        {s[2]}         {s[3]}    {s[4]}")
    print()

# Function for revenue analysis
def revenue_analysis():
    cursor.execute('''
    SELECT SUM(Products.price * Sales.quantity_sold) FROM Sales
    JOIN Products ON Sales.product_id = Products.product_id
    ''')
    total_revenue = cursor.fetchone()[0]
    total_revenue = total_revenue if total_revenue else 0
    print(f"Total Revenue: {total_revenue}")

    cursor.execute('''
    SELECT Products.product_name, SUM(Products.price * Sales.quantity_sold) as revenue
    FROM Sales
    JOIN Products ON Sales.product_id = Products.product_id
    GROUP BY Products.product_id
    ORDER BY revenue DESC
    ''')
    product_revenue = cursor.fetchall()
    print("Revenue by Product:")
    for pr in product_revenue:
        print(f"{pr[0]}: {pr[1]}")

    if product_revenue:
        print(f"Top Selling Product: {product_revenue[0][0]}")
    print()

# Function to search sales by date
def search_sales_by_date():
    date = input("Enter Date to Search (YYYY-MM-DD): ")
    cursor.execute('''
    SELECT Sales.sale_id, Products.product_name, Sales.quantity_sold, Sales.sale_date, (Products.price * Sales.quantity_sold) as total
    FROM Sales
    JOIN Products ON Sales.product_id = Products.product_id
    WHERE Sales.sale_date=?
    ''', (date,))
    sales = cursor.fetchall()
    if not sales:
        print("No sales found on this date.\n")
        return
    print("Sale ID  Product Name   Quantity   Date         Total Amount")
    for s in sales:
        print(f"{s[0]}        {s[1]}        {s[2]}         {s[3]}    {s[4]}")
    print()

# ======= MAIN MENU =======
def main_menu():
    while True:
        print("===== Sales and Revenue Analysis =====")
        print("1. Add Product")
        print("2. Record a Sale")
        print("3. View Products")
        print("4. View Sales")
        print("5. Revenue Analysis")
        print("6. Search Sales by Date")
        print("7. Exit")
        choice = input("Enter your choice (1-7): ")
        print()

        if choice == "1":
            add_product()
        elif choice == "2":
            record_sale()
        elif choice == "3":
            view_products()
        elif choice == "4":
            view_sales()
        elif choice == "5":
            revenue_analysis()
        elif choice == "6":
            search_sales_by_date()
        elif choice == "7":
            print("Exiting Program. Goodbye!")
            break
        else:
            print("Invalid Choice! Try again.\n")

# Run the program
main_menu()

# Close the database connection when done
conn.close()