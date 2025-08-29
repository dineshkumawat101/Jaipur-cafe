
# --------------------------------------------------------
# JAIPUR CAFE PROJECT
# --------------------------------------------------------
import mysql.connector
import cv2 as cv
from colorama import Fore, Back, Style
import pandas as pd
import matplotlib.pyplot as plt

# ------------------ DATABASE CONNECTION ------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",           
    password="palara##11",   # ✅ Correct password
    database="jaipur_cafe"
)
cursor = conn.cursor()

# ------------------ SALES REPORT FUNCTION ------------------
def generate_report():
    df = pd.read_sql("SELECT * FROM orders", conn)

    print("\n--- SALES REPORT ---")
    print(df)

    plt.figure(figsize=(6, 4))
    df.groupby("payment_mode")["total_amount"].sum().plot(kind="bar")
    plt.title("Sales by Payment Mode")
    plt.ylabel("Total Amount (Rs.)")
    plt.show()

# ------------------ SHOW MENU ------------------
def show_menu(category):
    cursor.execute("SELECT id, item_name, price FROM menu WHERE category=%s", (category,))
    rows = cursor.fetchall()

    print(f"\n{category.upper()} MENU".center(60, "-"))
    for r in rows:
        print(f"{r[0]}. {r[1]} - Rs.{r[2]}")
    print("-" * 60)

    return rows

# ------------------ ORDER FOOD ------------------
def order_food(category, tax_rate):
    rows = show_menu(category)
    total = 0
    ordered_items = []

    while True:
        try:
            item_id = int(input("Enter item ID: "))
            qty = int(input("Enter quantity: "))

            cursor.execute("SELECT item_name, price FROM menu WHERE id=%s", (item_id,))
            item = cursor.fetchone()

            if not item:
                print("Invalid item ID!")
                continue

            food, price = item
            cost = price * qty
            total += cost
            ordered_items.append((food, qty, price, cost))
            print(f"Added {qty} x {food} = Rs.{cost}")

        except ValueError:
            print("Please enter valid numbers only!")
            continue

        more = input("Do you want to order more? (yes/no): ").lower()
        if more == "no":
            break

    # -------- BILL --------
    tax = total * tax_rate
    final = total + tax

    print("\nBILL".center(60, "-"))
    for food, qty, price, cost in ordered_items:
        print(f"{food} x {qty} = Rs.{cost}")

    print(Fore.RED + Back.YELLOW + Style.DIM + f"\nAmount = Rs.{total}")
    print(Fore.RED + Back.YELLOW + Style.DIM + f"Tax = Rs.{round(tax,2)}")
    print(Fore.RED + Back.YELLOW + Style.DIM + f"Total = Rs.{round(final,2)}")
    print(Style.RESET_ALL)
    print("-" * 60)

    return final, ordered_items

# ------------------ MAIN PROGRAM ------------------
print("\t\tJAIPUR CAFE")
print("\t\tSince 1991")
print("\t\twww.jaipur_cafe.in")

mode_type = input("\nEnter mode (customer/admin): ").lower()

if mode_type == "customer":
    choice = input("Enter menu type (northindian/southindian/westindian): ").lower()

    if choice == "northindian":
        total, items = order_food("northindian", 0.10)
    elif choice == "southindian":
        total, items = order_food("southindian", 0.05)
    elif choice == "westindian":
        total, items = order_food("westindian", 0.05)
    else:
        print("Invalid menu type.")
        conn.close()
        exit()

    # ------------------ PAYMENT ------------------
    mode = input("\nEnter payment mode (cash/online): ").lower()

    if mode == "cash":
        print("Please collect the bill.\nThanks for visiting!")

    elif mode == "online":
        print("Scan the QR code on your phone.")
        qr = cv.imread(r"D:\qr.jpg")
        if qr is None:
            print("QR code image not found.")
        else:
            cv.imshow("Scan QR", qr)
            cv.waitKey(5000)   # ✅ Auto close in 5 sec
            cv.destroyAllWindows()
        print("Payment done. Thanks for visiting!")

    else:
        print("Invalid payment mode.")

    # ------------------ SAVE ORDER TO DB ------------------
    cursor.execute("INSERT INTO orders (total_amount, payment_mode) VALUES (%s, %s)", (total, mode))
    order_id = cursor.lastrowid

    for food, qty, price, cost in items:
        cursor.execute(
            "INSERT INTO order_items (order_id, food, qty, price) VALUES (%s, %s, %s, %s)",
            (order_id, food, qty, price)
        )

    conn.commit()

elif mode_type == "admin":
    ask = input("Do you want to see sales report? (yes/no): ").lower()
    if ask == "yes":
        generate_report()

else:
    print("Invalid mode.")

conn.close()