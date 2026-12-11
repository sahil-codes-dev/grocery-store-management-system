import sqlite3
from datetime import datetime

# ---------------- DATABASE ----------------

conn = sqlite3.connect("grocery.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    quantity INTEGER NOT NULL
)
""")

conn.commit()


# ---------------- ADD PRODUCT ----------------

def add_product():
    print("\n--- Add Product ---")

    name = input("Enter product name: ")

    try:
        price = float(input("Enter price: "))
        quantity = int(input("Enter quantity: "))

        if price < 0 or quantity < 0:
            print("Price aur quantity negative nahi ho sakti.")
            return

        cursor.execute(
            "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
            (name, price, quantity)
        )

        conn.commit()
        print("Product successfully added!")

    except ValueError:
        print("Please enter valid price and quantity.")


# ---------------- VIEW PRODUCTS ----------------

def view_products():
    print("\n--- Product List ---")

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    if not products:
        print("No products available.")
        return

    print("-" * 60)
    print(f"{'ID':<5}{'Name':<25}{'Price':<15}{'Stock':<10}")
    print("-" * 60)

    for product in products:
        print(
            f"{product[0]:<5}"
            f"{product[1]:<25}"
            f"₹{product[2]:<14.2f}"
            f"{product[3]:<10}"
        )

    print("-" * 60)


# ---------------- SEARCH PRODUCT ----------------

def search_product():
    print("\n--- Search Product ---")

    name = input("Enter product name: ")

    cursor.execute(
        "SELECT * FROM products WHERE name LIKE ?",
        ('%' + name + '%',)
    )

    products = cursor.fetchall()

    if not products:
        print("Product not found.")
        return

    for product in products:
        print(
            f"ID: {product[0]} | "
            f"Name: {product[1]} | "
            f"Price: ₹{product[2]:.2f} | "
            f"Stock: {product[3]}"
        )


# ---------------- UPDATE STOCK ----------------

def update_stock():
    print("\n--- Update Stock ---")

    try:
        product_id = int(input("Enter product ID: "))
        new_quantity = int(input("Enter new quantity: "))

        if new_quantity < 0:
            print("Quantity negative nahi ho sakti.")
            return

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            print("Product not found.")
            return

        cursor.execute(
            "UPDATE products SET quantity = ? WHERE id = ?",
            (new_quantity, product_id)
        )

        conn.commit()
        print("Stock updated successfully!")

    except ValueError:
        print("Please enter a valid number.")


# ---------------- DELETE PRODUCT ----------------

def delete_product():
    print("\n--- Delete Product ---")

    try:
        product_id = int(input("Enter product ID: "))

        cursor.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        )

        product = cursor.fetchone()

        if not product:
            print("Product not found.")
            return

        cursor.execute(
            "DELETE FROM products WHERE id = ?",
            (product_id,)
        )

        conn.commit()
        print("Product deleted successfully!")

    except ValueError:
        print("Please enter a valid product ID.")


# ---------------- GENERATE BILL ----------------

def generate_bill():
    print("\n--- Generate Bill ---")

    bill_items = []
    total = 0

    while True:
        view_products()

        try:
            product_id = int(
                input("\nEnter Product ID (0 to finish): ")
            )

            if product_id == 0:
                break

            cursor.execute(
                "SELECT * FROM products WHERE id = ?",
                (product_id,)
            )

            product = cursor.fetchone()

            if not product:
                print("Product not found.")
                continue

            quantity = int(
                input(f"Enter quantity of {product[1]}: ")
            )

            if quantity <= 0:
                print("Quantity must be greater than 0.")
                continue

            if quantity > product[3]:
                print("Not enough stock available.")
                continue

            amount = product[2] * quantity
            total += amount

            bill_items.append(
                (product[1], product[2], quantity, amount)
            )

            # Reduce stock
            new_stock = product[3] - quantity

            cursor.execute(
                "UPDATE products SET quantity = ? WHERE id = ?",
                (new_stock, product_id)
            )

            conn.commit()

            print(f"{product[1]} added to bill.")

        except ValueError:
            print("Please enter valid numbers.")

    if not bill_items:
        print("Bill is empty.")
        return

    # ---------------- BILL DISPLAY ----------------

    print("\n")
    print("=" * 60)
    print("                 GROCERY STORE")
    print("=" * 60)

    print("Date:", datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    print("-" * 60)

    print(
        f"{'Product':<20}"
        f"{'Price':<12}"
        f"{'Qty':<8}"
        f"{'Amount':<12}"
    )

    print("-" * 60)

    for item in bill_items:
        name, price, quantity, amount = item

        print(
            f"{name:<20}"
            f"₹{price:<11.2f}"
            f"{quantity:<8}"
            f"₹{amount:<11.2f}"
        )

    print("-" * 60)
    print(f"{'TOTAL':<40} ₹{total:.2f}")
    print("=" * 60)

    print("Thank you for shopping!")


# ---------------- MAIN MENU ----------------

def main():

    while True:

        print("\n")
        print("=" * 40)
        print("      GROCERY STORE MANAGEMENT")
        print("=" * 40)

        print("1. Add Product")
        print("2. View Products")
        print("3. Search Product")
        print("4. Update Stock")
        print("5. Delete Product")
        print("6. Generate Bill")
        print("7. Exit")

        print("=" * 40)

        choice = input("Enter your choice: ")

        if choice == "1":
            add_product()

        elif choice == "2":
            view_products()

        elif choice == "3":
            search_product()

        elif choice == "4":
            update_stock()

        elif choice == "5":
            delete_product()

        elif choice == "6":
            generate_bill()

        elif choice == "7":
            print("Thank you!")
            break

        else:
            print("Invalid choice. Please try again.")


# ---------------- START PROGRAM ----------------

if __name__ == "__main__":
    main()

    conn.close()