"""
RESTAURANT CASHIER SYSTEM
A beginner-friendly Python command-line cashier application.

Run:
    python main.py

Features:
- Restaurant menu with item names, categories, descriptions, and prices
- Add items to an order by menu number
- Change quantities and remove items
- Calculate subtotal, tax, discount, and total
- Print and save receipts
- View daily sales summary

All prices are in Egyptian Pounds (EGP).
"""

from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
from pathlib import Path

RESTAURANT_NAME = "THE HUNGRY FORK"
CURRENCY = "EGP"
TAX_RATE = Decimal("0.14")  # 14% VAT example; adjust to your local requirements.
DATA_FILE = Path("sales.json")
RECEIPTS_DIR = Path("receipts")

# Each menu item has an ID, name, category, description, and price.
MENU = [
    {"id": 1, "name": "Classic Beef Burger", "category": "Burgers",
     "description": "Beef patty, lettuce, tomato, cheese, and house sauce", "price": Decimal("180.00")},
    {"id": 2, "name": "Crispy Chicken Burger", "category": "Burgers",
     "description": "Crispy chicken, lettuce, pickles, and mayonnaise", "price": Decimal("155.00")},
    {"id": 3, "name": "Double Cheese Burger", "category": "Burgers",
     "description": "Two beef patties with double cheese", "price": Decimal("230.00")},
    {"id": 4, "name": "Margherita Pizza", "category": "Pizza",
     "description": "Tomato sauce, mozzarella, and fresh basil", "price": Decimal("190.00")},
    {"id": 5, "name": "Chicken BBQ Pizza", "category": "Pizza",
     "description": "Chicken, BBQ sauce, mozzarella, and onion", "price": Decimal("245.00")},
    {"id": 6, "name": "Alfredo Chicken Pasta", "category": "Pasta",
     "description": "Penne pasta, grilled chicken, and creamy Alfredo sauce", "price": Decimal("210.00")},
    {"id": 7, "name": "Spaghetti Bolognese", "category": "Pasta",
     "description": "Spaghetti with beef and tomato sauce", "price": Decimal("200.00")},
    {"id": 8, "name": "French Fries", "category": "Sides",
     "description": "Golden crispy potato fries", "price": Decimal("65.00")},
    {"id": 9, "name": "Chicken Wings (6 pcs)", "category": "Sides",
     "description": "Six spicy or classic chicken wings", "price": Decimal("125.00")},
    {"id": 10, "name": "Caesar Salad", "category": "Sides",
     "description": "Lettuce, parmesan, croutons, and Caesar dressing", "price": Decimal("110.00")},
    {"id": 11, "name": "Cola", "category": "Drinks",
     "description": "Chilled soft drink, 330 ml", "price": Decimal("35.00")},
    {"id": 12, "name": "Fresh Orange Juice", "category": "Drinks",
     "description": "Freshly squeezed orange juice", "price": Decimal("60.00")},
    {"id": 13, "name": "Mineral Water", "category": "Drinks",
     "description": "Bottled water, 500 ml", "price": Decimal("20.00")},
    {"id": 14, "name": "Chocolate Brownie", "category": "Desserts",
     "description": "Warm chocolate brownie", "price": Decimal("85.00")},
    {"id": 15, "name": "Cheesecake", "category": "Desserts",
     "description": "Classic creamy cheesecake slice", "price": Decimal("95.00")},
]


def money(value):
    """Format a Decimal value as Egyptian pounds."""
    return f"{value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f} {CURRENCY}"


def pause():
    input("\nPress Enter to continue...")


def show_menu():
    print("\n" + "=" * 86)
    print(f"{RESTAURANT_NAME:^86}")
    print("RESTAURANT MENU".center(86))
    print("=" * 86)
    current_category = None

    for item in MENU:
        if item["category"] != current_category:
            current_category = item["category"]
            print(f"\n--- {current_category.upper()} ---")
        print(f'{item["id"]:>2}. {item["name"]:<28} {money(item["price"]):>16}')
        print(f'    {item["description"]}')

    print("\n" + "-" * 86)


def get_menu_item(item_id):
    for item in MENU:
        if item["id"] == item_id:
            return item
    return None


def get_positive_integer(prompt):
    while True:
        value = input(prompt).strip()
        try:
            number = int(value)
            if number > 0:
                return number
            print("Please enter a number greater than zero.")
        except ValueError:
            print("Please enter a whole number, such as 2 or 5.")


def get_discount(subtotal):
    """Ask for an optional discount percentage, from 0 to 100."""
    while True:
        raw = input("Discount percentage (press Enter for none): ").strip()
        if not raw:
            return Decimal("0")
        try:
            percentage = Decimal(raw)
            if Decimal("0") <= percentage <= Decimal("100"):
                return (subtotal * percentage / Decimal("100")).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            print("Discount must be between 0 and 100.")
        except InvalidOperation:
            print("Please enter a valid percentage.")


def calculate_totals(cart, discount=Decimal("0")):
    subtotal = sum(
        (entry["item"]["price"] * entry["quantity"] for entry in cart.values()),
        Decimal("0")
    )
    discount = min(discount, subtotal)
    taxable_amount = subtotal - discount
    tax = (taxable_amount * TAX_RATE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    total = taxable_amount + tax
    return subtotal, discount, tax, total


def print_receipt(order_number, cart, payment_method, discount):
    subtotal, discount, tax, total = calculate_totals(cart, discount)
    now = datetime.now()

    lines = [
        "=" * 54,
        RESTAURANT_NAME.center(54),
        "CUSTOMER RECEIPT".center(54),
        "=" * 54,
        f"Order number: {order_number}",
        f"Date: {now.strftime('%Y-%m-%d %H:%M:%S')}",
        "-" * 54,
        f'{"ITEM":<27} {"QTY":>4} {"PRICE":>10} {"TOTAL":>10}',
        "-" * 54,
    ]

    for entry in cart.values():
        item = entry["item"]
        quantity = entry["quantity"]
        line_total = item["price"] * quantity
        lines.append(f'{item["name"][:27]:<27} {quantity:>4} {money(item["price"]):>10} {money(line_total):>10}')

    lines.extend([
        "-" * 54,
        f'{"Subtotal:":>37} {money(subtotal):>16}',
        f'{"Discount:":>37} {money(discount):>16}',
        f'{"VAT (14%):":>37} {money(tax):>16}',
        f'{"TOTAL:":>37} {money(total):>16}',
        f"Payment method: {payment_method}",
        "=" * 54,
        "Thank you for dining with us!".center(54),
        "Have a wonderful day!".center(54),
        "=" * 54,
    ])

    receipt_text = "\n".join(lines)
    print("\n" + receipt_text)

    RECEIPTS_DIR.mkdir(exist_ok=True)
    receipt_path = RECEIPTS_DIR / f"receipt_{order_number}.txt"
    receipt_path.write_text(receipt_text, encoding="utf-8")
    print(f"\nReceipt saved to: {receipt_path}")
    return {
        "order_number": order_number,
        "date": now.isoformat(timespec="seconds"),
        "items": [
            {
                "name": entry["item"]["name"],
                "quantity": entry["quantity"],
                "unit_price": str(entry["item"]["price"]),
                "line_total": str(entry["item"]["price"] * entry["quantity"]),
            }
            for entry in cart.values()
        ],
        "subtotal": str(subtotal),
        "discount": str(discount),
        "tax": str(tax),
        "total": str(total),
        "payment_method": payment_method,
    }


def save_sale(sale):
    sales = load_sales()
    sales.append(sale)
    DATA_FILE.write_text(json.dumps(sales, indent=4), encoding="utf-8")


def load_sales():
    if not DATA_FILE.exists():
        return []
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        print("Warning: sales data could not be read. Starting with an empty sales list.")
        return []


def take_order():
    cart = {}

    while True:
        show_menu()
        print("Enter an item number to add it.")
        print("Enter 0 when you have finished adding items.")
        try:
            item_id = int(input("\nMenu item number: ").strip())
        except ValueError:
            print("Please enter a valid menu number.")
            continue

        if item_id == 0:
            break

        item = get_menu_item(item_id)
        if item is None:
            print("That menu number does not exist.")
            continue

        quantity = get_positive_integer(f'Quantity for {item["name"]}: ')

        if item_id in cart:
            cart[item_id]["quantity"] += quantity
        else:
            cart[item_id] = {"item": item, "quantity": quantity}

        print(f'Added {quantity} x {item["name"]} to the order.')

    if not cart:
        print("No items were added. Order cancelled.")
        return

    print("\n--- ORDER SUMMARY ---")
    for entry in cart.values():
        item = entry["item"]
        quantity = entry["quantity"]
        print(f'{quantity} x {item["name"]} = {money(item["price"] * quantity)}')

    subtotal, _, _, _ = calculate_totals(cart)
    print("Subtotal:", money(subtotal))

    discount = get_discount(subtotal)
    print("\nPayment methods:")
    print("1. Cash")
    print("2. Card")
    print("3. Mobile wallet")

    payment_choices = {"1": "Cash", "2": "Card", "3": "Mobile wallet"}
    while True:
        payment_choice = input("Choose payment method (1-3): ").strip()
        if payment_choice in payment_choices:
            payment_method = payment_choices[payment_choice]
            break
        print("Please choose 1, 2, or 3.")

    sales = load_sales()
    order_number = len(sales) + 1
    sale = print_receipt(order_number, cart, payment_method, discount)
    save_sale(sale)
    print("Sale saved successfully.")


def sales_report():
    sales = load_sales()
    print("\n" + "=" * 54)
    print("DAILY / ALL-TIME SALES REPORT".center(54))
    print("=" * 54)

    if not sales:
        print("No completed sales yet.")
        return

    today = datetime.now().date().isoformat()
    todays_sales = [
        sale for sale in sales
        if sale.get("date", "").startswith(today)
    ]

    today_total = sum((Decimal(sale["total"]) for sale in todays_sales), Decimal("0"))
    all_total = sum((Decimal(sale["total"]) for sale in sales), Decimal("0"))

    print(f"Orders today: {len(todays_sales)}")
    print(f"Sales today: {money(today_total)}")
    print(f"All-time orders: {len(sales)}")
    print(f"All-time sales: {money(all_total)}")
    print("\nRecent orders:")

    for sale in sales[-5:][::-1]:
        print(
            f'Order #{sale["order_number"]} | '
            f'{sale["date"]} | {money(Decimal(sale["total"]))}'
        )


def main():
    while True:
        print("\n" + "=" * 54)
        print(f"{RESTAURANT_NAME:^54}")
        print("CASHIER MANAGEMENT SYSTEM".center(54))
        print("=" * 54)
        print("1. Display restaurant menu")
        print("2. Create a new customer order")
        print("3. View sales report")
        print("4. Exit")

        choice = input("\nSelect an option (1-4): ").strip()

        if choice == "1":
            show_menu()
            pause()
        elif choice == "2":
            take_order()
            pause()
        elif choice == "3":
            sales_report()
            pause()
        elif choice == "4":
            print("\nThank you for using the cashier system. Goodbye!")
            break
        else:
            print("Invalid option. Please choose from 1 to 4.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nApplication closed.")
