import pandas as pd
import numpy as np
from datetime import date, timedelta
import random
import os

# ─── Seed ───────────────────────────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ─── Constants ───────────────────────────────────────────────────────────────
OUTPUT_FILE = r"C:\Data\FMCG_Reports.xlsx"
os.makedirs(r"C:\Data", exist_ok=True)

BRANDS = ["Mihan", "Frootland"]

SKUS = [
    # Mihan
    {"SKU_ID": "MH001", "SKU_Name": "Mihan UHT Milk 1L",       "Brand": "Mihan",     "Category": "Dairy",    "Unit_Price": 85000,  "Cost": 58000},
    {"SKU_ID": "MH002", "SKU_Name": "Mihan Yogurt 500g",        "Brand": "Mihan",     "Category": "Dairy",    "Unit_Price": 42000,  "Cost": 28000},
    {"SKU_ID": "MH003", "SKU_Name": "Mihan Butter 100g",        "Brand": "Mihan",     "Category": "Dairy",    "Unit_Price": 65000,  "Cost": 44000},
    {"SKU_ID": "MH004", "SKU_Name": "Mihan Cream 200g",         "Brand": "Mihan",     "Category": "Dairy",    "Unit_Price": 38000,  "Cost": 25000},
    {"SKU_ID": "MH005", "SKU_Name": "Mihan Cheese 400g",        "Brand": "Mihan",     "Category": "Dairy",    "Unit_Price": 120000, "Cost": 82000},
    {"SKU_ID": "MH006", "SKU_Name": "Mihan Doogh 1L",           "Brand": "Mihan",     "Category": "Beverage", "Unit_Price": 32000,  "Cost": 20000},
    {"SKU_ID": "MH007", "SKU_Name": "Mihan Ice Cream 500ml",    "Brand": "Mihan",     "Category": "Frozen",   "Unit_Price": 75000,  "Cost": 50000},
    {"SKU_ID": "MH008", "SKU_Name": "Mihan Milk 200ml",         "Brand": "Mihan",     "Category": "Dairy",    "Unit_Price": 18000,  "Cost": 11000},
    # Frootland
    {"SKU_ID": "FL001", "SKU_Name": "Frootland Apple Juice 1L", "Brand": "Frootland", "Category": "Beverage", "Unit_Price": 95000,  "Cost": 62000},
    {"SKU_ID": "FL002", "SKU_Name": "Frootland Orange Juice 1L","Brand": "Frootland", "Category": "Beverage", "Unit_Price": 98000,  "Cost": 64000},
    {"SKU_ID": "FL003", "SKU_Name": "Frootland Mango Nectar 1L","Brand": "Frootland", "Category": "Beverage", "Unit_Price": 88000,  "Cost": 57000},
    {"SKU_ID": "FL004", "SKU_Name": "Frootland Mixed Juice 330ml","Brand":"Frootland", "Category": "Beverage", "Unit_Price": 35000,  "Cost": 22000},
    {"SKU_ID": "FL005", "SKU_Name": "Frootland Peach Nectar 1L","Brand": "Frootland", "Category": "Beverage", "Unit_Price": 90000,  "Cost": 59000},
    {"SKU_ID": "FL006", "SKU_Name": "Frootland Tomato Juice 1L","Brand": "Frootland", "Category": "Beverage", "Unit_Price": 82000,  "Cost": 54000},
    {"SKU_ID": "FL007", "SKU_Name": "Frootland Grape Juice 1L", "Brand": "Frootland", "Category": "Beverage", "Unit_Price": 92000,  "Cost": 60000},
    {"SKU_ID": "FL008", "SKU_Name": "Frootland Strawberry 330ml","Brand":"Frootland", "Category": "Beverage", "Unit_Price": 36000,  "Cost": 23000},
]

REGIONS = ["Tehran", "Isfahan", "Mashhad", "Shiraz", "Tabriz", "Ahvaz", "Kerman", "Rasht"]

CHANNELS = ["Modern Trade", "Traditional Trade", "HoReCa", "Online", "Wholesale"]

DISTRIBUTORS = [
    {"Dist_ID": f"D{i:02d}", "Dist_Name": f"Distributor_{i:02d}",
     "Region": REGIONS[i % len(REGIONS)], "Channel": CHANNELS[i % len(CHANNELS)]}
    for i in range(1, 21)
]

# ─── Date Range ───────────────────────────────────────────────────────────────
START_DATE = date(2024, 1, 1)
END_DATE   = date(2024, 12, 31)
ALL_DATES  = [START_DATE + timedelta(days=x) for x in range((END_DATE - START_DATE).days + 1)]
WEEKDAYS   = [d for d in ALL_DATES if d.weekday() < 5]  # Mon–Fri

# ─── Visitors ────────────────────────────────────────────────────────────────
print("Generating Visitors...")
visitors = []
for i in range(1, 51):
    region = random.choice(REGIONS)
    visitors.append({
        "Visitor_ID":   f"V{i:03d}",
        "Visitor_Name": f"Visitor_{i:03d}",
        "Region":       region,
        "Channel":      random.choice(CHANNELS),
        "Supervisor":   f"SUP{((i-1)//10)+1:02d}",
        "Join_Date":    START_DATE - timedelta(days=random.randint(30, 730)),
        "Monthly_Target_IRR": random.randint(800_000_000, 2_000_000_000),
    })
df_visitors = pd.DataFrame(visitors)

# ─── Customers ───────────────────────────────────────────────────────────────
print("Generating Customers...")
customer_types = ["Supermarket", "Grocery", "Restaurant", "Cafe", "Wholesale", "Online Shop"]
customers = []
for i in range(1, 501):
    region = random.choice(REGIONS)
    visitor = random.choice([v for v in visitors if v["Region"] == region] or visitors)
    customers.append({
        "Customer_ID":   f"C{i:04d}",
        "Customer_Name": f"Customer_{i:04d}",
        "Type":          random.choice(customer_types),
        "Region":        region,
        "Channel":       random.choice(CHANNELS),
        "Visitor_ID":    visitor["Visitor_ID"],
        "Dist_ID":       random.choice(DISTRIBUTORS)["Dist_ID"],
        "Register_Date": START_DATE - timedelta(days=random.randint(0, 365)),
        "Credit_Limit":  random.randint(5_000_000, 50_000_000),
        "Is_Active":     random.choices([1, 0], weights=[85, 15])[0],
    })
df_customers = pd.DataFrame(customers)

# ─── SKUs DataFrame ──────────────────────────────────────────────────────────
df_skus = pd.DataFrame(SKUS)

# ─── Distributors DataFrame ──────────────────────────────────────────────────
df_distributors = pd.DataFrame(DISTRIBUTORS)

# ─── Sales Transactions ──────────────────────────────────────────────────────
print("Generating Sales (this may take a moment)...")

sku_list      = df_skus.to_dict("records")
customer_list = df_customers.to_dict("records")

# Monthly seasonality weights (Jan–Dec)
SEASONALITY = [0.7, 0.75, 0.85, 0.9, 1.0, 1.1, 1.2, 1.15, 1.0, 0.95, 1.1, 1.3]

sales = []
sale_id = 1

# ~6000 transactions over 12 months
for _ in range(6000):
    txn_date  = random.choice(WEEKDAYS)
    month_idx = txn_date.month - 1
    season_w  = SEASONALITY[month_idx]

    customer  = random.choice(customer_list)
    sku       = random.choice(sku_list)
    visitor   = next((v for v in visitors if v["Visitor_ID"] == customer["Visitor_ID"]), visitors[0])

    base_qty  = random.randint(1, 50)
    qty       = max(1, int(base_qty * season_w * random.uniform(0.8, 1.2)))

    discount_pct = random.choices([0, 5, 10, 15, 20], weights=[40, 25, 20, 10, 5])[0]
    unit_price   = sku["Unit_Price"]
    unit_cost    = sku["Cost"]
    gross_sales  = qty * unit_price
    discount_amt = gross_sales * discount_pct / 100
    net_sales    = gross_sales - discount_amt
    cogs         = qty * unit_cost
    gross_profit = net_sales - cogs

    promo_flag = 1 if discount_pct >= 10 else 0

    sales.append({
        "Sale_ID":       f"S{sale_id:06d}",
        "Date":          txn_date,
        "Month":         txn_date.strftime("%Y-%m"),
        "Quarter":       f"Q{(txn_date.month-1)//3+1}",
        "Year":          txn_date.year,
        "Customer_ID":   customer["Customer_ID"],
        "Customer_Type": customer["Type"],
        "Visitor_ID":    visitor["Visitor_ID"],
        "Region":        customer["Region"],
        "Channel":       customer["Channel"],
        "Dist_ID":       customer["Dist_ID"],
        "SKU_ID":        sku["SKU_ID"],
        "SKU_Name":      sku["SKU_Name"],
        "Brand":         sku["Brand"],
        "Category":      sku["Category"],
        "Qty":           qty,
        "Unit_Price":    unit_price,
        "Unit_Cost":     unit_cost,
        "Gross_Sales":   gross_sales,
        "Discount_Pct":  discount_pct,
        "Discount_Amt":  discount_amt,
        "Net_Sales":     net_sales,
        "COGS":          cogs,
        "Gross_Profit":  gross_profit,
        "GP_Margin_Pct": round(gross_profit / net_sales * 100, 2) if net_sales > 0 else 0,
        "Promo_Flag":    promo_flag,
        "Return_Flag":   random.choices([0, 1], weights=[95, 5])[0],
    })
    sale_id += 1

df_sales = pd.DataFrame(sales)
df_sales["Date"] = pd.to_datetime(df_sales["Date"])

# ─── Targets ─────────────────────────────────────────────────────────────────
print("Generating Targets...")
targets = []
for v in visitors:
    for m in range(1, 13):
        targets.append({
            "Visitor_ID":    v["Visitor_ID"],
            "Region":        v["Region"],
            "Month":         f"2024-{m:02d}",
            "Sales_Target":  int(v["Monthly_Target_IRR"] * SEASONALITY[m-1]),
            "Visit_Target":  random.randint(80, 150),
            "NewCust_Target": random.randint(2, 8),
        })
df_targets = pd.DataFrame(targets)

# ─── Returns ─────────────────────────────────────────────────────────────────
df_returns = df_sales[df_sales["Return_Flag"] == 1][
    ["Sale_ID", "Date", "Customer_ID", "SKU_ID", "Qty", "Net_Sales"]
].copy()
df_returns.rename(columns={"Net_Sales": "Return_Value"}, inplace=True)
df_returns["Return_Reason"] = np.random.choice(
    ["Damaged", "Expired", "Wrong Item", "Customer Request"], size=len(df_returns)
)

print(f"\n✓ Data generated:")
print(f"  Sales rows   : {len(df_sales):,}")
print(f"  Customers    : {len(df_customers):,}")
print(f"  Visitors     : {len(df_visitors):,}")
print(f"  SKUs         : {len(df_skus):,}")
print(f"  Returns      : {len(df_returns):,}")

# ─── Save to Excel ────────────────────────────────────────────────────────────
print(f"\nSaving raw data to {OUTPUT_FILE} ...")
with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as writer:
    df_sales.to_excel(writer,        sheet_name="Sales",        index=False)
    df_customers.to_excel(writer,    sheet_name="Customers",    index=False)
    df_visitors.to_excel(writer,     sheet_name="Visitors",     index=False)
    df_skus.to_excel(writer,         sheet_name="SKUs",         index=False)
    df_distributors.to_excel(writer, sheet_name="Distributors", index=False)
    df_targets.to_excel(writer,      sheet_name="Targets",      index=False)
    df_returns.to_excel(writer,      sheet_name="Returns",      index=False)

print("✓ Raw data saved. Now run build_reports.py")
