"""Create the fictional messy sample files used by the demo.

Every name, phone number and email below is made up. Emails use example.com.
Run:  python generate_samples.py
"""
from pathlib import Path

import pandas as pd

OUT = Path("sample_data")
OUT.mkdir(exist_ok=True)

january = [
    # Order ID, Customer Name, Mobile, Email ID, Order Date, Product, Total, City
    ["ord-1001", "  aarav   mehta ", "98765 43210", "Aarav.Mehta@Example.com ", "05/01/2026", "cotton shirt", "Rs. 1,299", "new delhi"],
    ["ORD-1002", "Priya SHARMA", "+91-91234-56789", "priya.sharma@example.com", "2026-01-07", "denim jacket", "₹2,450", "GURUGRAM"],
    ["ORD-1003", "rohan verma", "09876501234", "rohan.verma@example", "7 Jan 2026", "polo tshirt", "850", "noida"],
    ["ord-1001", "Aarav Mehta", "9876543210", "aarav.mehta@example.com", "05/01/2026", "Cotton Shirt", "1299", "New Delhi"],
    ["ORD-1004", "sneha  kapoor", "0091 99887 76655", "", "12-01-2026", "Track pants", "Rs 699.50", "faridabad"],
    ["ORD-1005", "Karan Malhotra", "12345", "karan.m@example.com", "15.01.2026", "hoodie", "₹1,899", "delhi"],
    ["ORD-1006", "Neha Gupta", "7012345678", "NEHA.GUPTA@EXAMPLE.COM", "not available", "kurta set", "Rs. 1,150", "Ghaziabad"],
    ["ORD-1007", "vikram singh", "8123456789", "vikram.singh@example.com", "20/01/2026", "leather belt", "", "new delhi"],
]

february = [
    ["Order No", "Name", "Phone", "E-mail", "Date", "Item", "Total (INR)", "Town"],
    ["ORD-1008", "anjali  rao", "98111 22233", "anjali.rao@example.com", "02/02/2026", "linen shirt", "Rs. 1,450", "gurugram"],
    ["ord-1002", "Priya Sharma", "9123456789", "priya.sharma@example.com", "2026-01-07", "Denim Jacket", "2450", "Gurugram"],
    ["ORD-1009", "ISHAAN KHANNA", "+91 99001 12233", "ishaan.k@example.com", "5 Feb 2026", "chino pants", "₹1,999", "noida"],
    ["ORD-1010", "pooja nair", "6001234567", "pooja.nair@example.com", "10/02/2026", "winter scarf", "Rs. 499", "new  delhi"],
    ["ORD-1011", "Manish Arora", "9988776655", "manish.arora@example", "14-02-2026", "sweatshirt", "1,299.00", "delhi"],
    ["ORD-1012", "Divya Bansal", "8899001122", "divya.bansal@example.com", "31/02/2026", "tote bag", "Rs. 599", "faridabad"],
]

jan_df = pd.DataFrame(january, columns=["Order ID", "Customer Name", "Mobile", "Email ID", "Order Date", "Product", "Total", "City"])
jan_df.to_csv(OUT / "messy_orders_jan.csv", index=False)

feb_df = pd.DataFrame(february[1:], columns=february[0])
feb_df.to_excel(OUT / "messy_orders_feb.xlsx", index=False)

print("Wrote", OUT / "messy_orders_jan.csv", "and", OUT / "messy_orders_feb.xlsx")
