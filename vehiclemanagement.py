import csv
import json
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

def clean(message):
    return input(message).strip().upper()

vehicles = {}
services = {}
bills = {}

def search(text):
    if text in vehicles:
        return text
    for vehicle_id, d in vehicles.items():
        if d["reg_no"] == text:
            return vehicle_id
    return None
def show(vehicle_id):
    d = vehicles[vehicle_id]
    print(vehicle_id, d["reg_no"], d["brand"], d["model"], d["owner"], sep=" | ")

def add_vehicle():
    vehicle_id = clean("Vehicle ID: ")
    if not vehicle_id:
        print("Vehicle ID cannot be empty.")
        return
    if vehicle_id in vehicles:
        print("ID already exists.")
        return

    reg_no = clean("Registration number: ")
    if not reg_no:
        print("Registration number cannot be empty.")
        return
    if search(reg_no):
        print("This vehicle is already registered")
        return

    vehicles[vehicle_id] = {
        "reg_no": reg_no,
        "model": input("Model: ").strip().title(),
        "brand": input("Brand: ").strip().title(),
        "owner": input("Owner name: ").strip().title()}
    print("Vehicle added!")
def display_all():
    if not vehicles:
        print("No vehicles registered yet.")
        return
    for vehicle_id in vehicles:
        show(vehicle_id)

def search_vehicle():
    vehicle_id = search(clean("Enter ID or registration number: "))
    if not vehicle_id:
        print("Vehicle not found.")
        return

    show(vehicle_id)
    choice = clean("U = update, D = delete, Enter = go back: ")
    if choice == "U":
        update_vehicle(vehicle_id)
    elif choice == "D":
        delete_vehicle(vehicle_id)
def delete_vehicle(vehicle_id):
    for s in services.values():
        if s["vehicle_id"] == vehicle_id:
            print("Cannot delete: this vehicle has service records.")
            return
    if clean("Are you sure? (y/n): ") == "Y":
        del vehicles[vehicle_id]
        print("Vehicle deleted.")
    else:
        print("Delete cancelled.")

def update_vehicle(vehicle_id):
    field = input("Change reg_no, model, brand or owner? ").strip().lower()
    if field not in vehicles[vehicle_id]:
        print("No such detail.")
        return

    new = input("New value: ").strip()
    if not new:
        print("Nothing changed.")
        return

    if field == "reg_no":
        new = new.upper()
        if search(new):
            print("That registration number is already in use.")
            return
    else:
        new = new.title()

    vehicles[vehicle_id][field] = new
    print("Successfully updated")
def owner_wise():
    if not vehicles:
        print("No vehicles registered yet.")
        return

    owners = {}
    for vehicle_id, d in vehicles.items():
        name = d["owner"]
        if name not in owners:
            owners[name] = []
        owners[name].append(vehicle_id)

    for name, ids in owners.items():
        print("\nOwner:", name)
        for vehicle_id in ids:
            show(vehicle_id)

def get_date(message):
    while True:
        date = input(message + " (DD/MM/YYYY): ").strip()
        parts = date.split("/")
        if len(parts) == 3 and parts[0].isdecimal() and parts[1].isdecimal() and parts[2].isdecimal():
            day = int(parts[0])
            month = int(parts[1])
            year = int(parts[2])
            days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
            if year % 4 == 0:
                days[1] = 29
            if 2000 <= year <= 2099 and 1 <= month <= 12 and 1 <= day <= days[month - 1]:
                return f"{day:02d}/{month:02d}/{year}"
        print("Invalid date. Example: 25/12/2026")
def get_cost(message):
    while True:
        cost = input(message).strip()
        if cost.isdecimal():
            return int(cost)
        print("Enter a valid cost. Example: 1500")

def save_service(status):
    service_id = clean("Enter Service ID: ")
    if not service_id:
        print("Service ID cannot be empty!")
        return
    if service_id in services:
        print("Service ID already exists!")
        return

    vehicle_id = search(clean("Enter Vehicle ID or registration number: "))
    if not vehicle_id:
        print("Vehicle not found!")
        return

    service_type = input("Enter Service Type: ").strip().title()
    date = get_date("Enter Date")
    cost = get_cost("Enter Cost: ")

    services[service_id] = {
        "vehicle_id": vehicle_id,
        "type": service_type,
        "date": date,
        "cost": cost,
        "status": status
    }
    print("Service saved with status:", status)
def add_service():
    save_service("Completed")

def schedule_service():
    save_service("Scheduled")

def update_service_status():
    service_id = clean("Enter Service ID: ")

    if service_id in services:
        print("Current status:", services[service_id]["status"])
        if services[service_id]["status"] in ["Completed", "Cancelled"]:
            print("This service is closed and cannot be changed.")
            return
        print("1. Scheduled")
        print("2. Completed")
        print("3. Cancelled")
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            services[service_id]["status"] = "Scheduled"
        elif choice == "2":
            services[service_id]["date"] = get_date("Enter Completion Date")
            services[service_id]["status"] = "Completed"
        elif choice == "3":
            services[service_id]["status"] = "Cancelled"
        else:
            print("Invalid choice!")
            return

        print("Service status updated!")
    else:
        print("Service ID not found!")
def service_history():
    vehicle_id = search(clean("Enter Vehicle ID or registration number: "))
    if not vehicle_id:
        print("Vehicle not found!")
        return

    found = False
    for service_id, s in services.items():
        if s["vehicle_id"] == vehicle_id:
            print(service_id, s["type"], s["date"], "Rs.", s["cost"], s["status"])
            found = True

    if found == False:
        print("No services found for this vehicle!")

def total_maintenance_cost():
    vehicle_id = search(clean("Enter Vehicle ID or registration number: "))
    if not vehicle_id:
        print("Vehicle not found!")
        return

    total = 0
    for service_id in services:
        if (services[service_id]["vehicle_id"] == vehicle_id
            and services[service_id]["status"] == "Completed"):
            total = total + services[service_id]["cost"]

    print("Total Maintenance Cost: Rs.", total)
def vehicles_due_for_service():
    parts = get_date("Enter Today's Date").split("/")
    current_date = int(parts[2]) * 12 + int(parts[1])
    found = False

    for vehicle_id in vehicles:
        latest_date = 0

        for service_id in services:
            if (services[service_id]["vehicle_id"] == vehicle_id
                and services[service_id]["status"] == "Completed"):
                parts = services[service_id]["date"].split("/")
                service_date = int(parts[2]) * 12 + int(parts[1])
                if service_date > latest_date:
                    latest_date = service_date

        if latest_date == 0 or current_date >= latest_date + 6:
            print("Vehicle ID:", vehicle_id)
            print("Owner:", vehicles[vehicle_id]["owner"])
            print("Vehicle Model:", vehicles[vehicle_id]["model"])
            if latest_date == 0:
                print("Never serviced - due for service!")
            else:
                print("Vehicle is due for service!")
            found = True

    if found == False:
        print("No vehicles are due for service!")

def completed_services():
    return [s for s in services.values() if s["status"] == "Completed"]
def total_revenue():
    total = 0
    for s in completed_services():
        total += s["cost"]
    return total

def average_cost():
    done = completed_services()
    if len(done) == 0:
        return 0
    return round(total_revenue() / len(done), 2)

def show_highest(counts, word):
    if not counts:
        print("No completed services yet.")
        return
    highest = max(counts.values())
    for name, n in counts.items():
        if n == highest:
            print(name, "-", n, word)

def most_popular_service():
    counts = {}
    for s in completed_services():
        name = s["type"]
        counts[name] = counts.get(name, 0) + 1
    show_highest(counts, "time(s)")
def top_3_models():
    count = {}
    for s in completed_services():
        model = vehicles[s["vehicle_id"]]["model"]
        count[model] = count.get(model, 0) + 1
    if not count:
        print("No completed services yet.")
        return
    top3 = sorted(count, key=count.get, reverse=True)[:3]
    print("Top 3 serviced models:")
    for model in top3:
        print(model, "-", count[model])

def brand_statistics():
    stats = {}
    for s in completed_services():
        brand = vehicles[s["vehicle_id"]]["brand"]
        if brand not in stats:
            stats[brand] = {"services": 0, "revenue": 0}
        stats[brand]["services"] += 1
        stats[brand]["revenue"] += s["cost"]
    if not stats:
        print("No completed services yet.")
        return
    for brand, data in stats.items():
        print(f"{brand}: {data['services']} service(s), revenue Rs. {data['revenue']}")

def top_customers():
    counts = {}
    for s in completed_services():
        owner = vehicles[s["vehicle_id"]]["owner"]
        counts[owner] = counts.get(owner, 0) + 1
    show_highest(counts, "visit(s)")
def make_bills():
    for service_id, s in services.items():
        bill_id = "B" + service_id
        if s["status"] == "Completed" and bill_id not in bills:
            bills[bill_id] = {
                "service_id": service_id,
                "amount": s["cost"],
                "payment": "Pending"
            }

def show_bills():
    if not bills:
        print("No bills yet.")
        return
    for bill_id, b in bills.items():
        print(bill_id, b["service_id"], "Rs.", b["amount"], b["payment"])

def pay_bill():
    bill_id = clean("Enter Bill ID: ")
    if bill_id not in bills:
        print("Bill not found.")
        return
    if bills[bill_id]["payment"] == "Paid":
        print("This bill is already paid.")
        return
    bills[bill_id]["payment"] = "Paid"
    print("Payment recorded.")
def save_data():
    make_bills()
    with open("vehicles.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["vehicle_id", "reg_no", "model", "brand", "owner"])
        for vehicle_id, d in vehicles.items():
            writer.writerow([vehicle_id, d["reg_no"], d["model"], d["brand"], d["owner"]])

    with open("services.json", "w") as f:
        json.dump(services, f, indent=4)

    with open("bills.json", "w") as f:
        json.dump(bills, f, indent=4)

def load_data():
    try:
        with open("vehicles.csv", newline="") as f:
            for row in csv.DictReader(f):
                vehicle_id = row.pop("vehicle_id")
                vehicles[vehicle_id] = row

        with open("services.json") as f:
            services.update(json.load(f))

        with open("bills.json") as f:
            bills.update(json.load(f))

        print("Loaded", len(vehicles), "vehicles and", len(services), "services.")
    except FileNotFoundError:
        print("No saved data found. Starting fresh.")
def monthly_report():
    month = input("Enter month (MM/YYYY): ").strip()
    if len(month) != 7 or month[2] != "/":
        print("Invalid month. Example: 12/2026")
        return

    count = 0
    revenue = 0
    paid = 0
    lines = ["AutoCare Report for " + month]

    for service_id, s in services.items():
        if s["status"] == "Completed" and s["date"][3:] == month:
            count += 1
            revenue += s["cost"]
            if bills["B" + service_id]["payment"] == "Paid":
                paid += s["cost"]
            lines.append(f"{s['date']} {service_id} {s['vehicle_id']} {s['type']} Rs. {s['cost']}")

    lines.append(f"Services completed: {count}")
    lines.append(f"Total revenue: Rs. {revenue}")
    lines.append(f"Paid: Rs. {paid}")
    lines.append(f"Pending: Rs. {revenue - paid}")

    report = "\n".join(lines)
    print(report)
    filename = "report_" + month.replace("/", "_") + ".txt"
    with open(filename, "w") as f:
        f.write(report)
    print("Report saved as", filename)
def vehicle_menu():
    while True:
        print("\n--- Vehicle Management ---")
        print("1. Add vehicle")
        print("2. Display all vehicles")
        print("3. Search / Update / Delete vehicle")
        print("4. Owner-wise details")
        print("0. Back to main menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_vehicle()
        elif choice == "2":
            display_all()
        elif choice == "3":
            search_vehicle()
        elif choice == "4":
            owner_wise()
        elif choice == "0":
            break
        else:
            print("Please enter a number from 0 to 4.")

        save_data()
def service_menu():
    while True:
        print("\n--- Service Management ---")
        print("1. Add service record")
        print("2. Schedule appointment")
        print("3. Update service status")
        print("4. Service history")
        print("5. Total maintenance cost")
        print("6. Vehicles due for service")
        print("0. Back to main menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            add_service()
        elif choice == "2":
            schedule_service()
        elif choice == "3":
            update_service_status()
        elif choice == "4":
            service_history()
        elif choice == "5":
            total_maintenance_cost()
        elif choice == "6":
            vehicles_due_for_service()
        elif choice == "0":
            break
        else:
            print("Please enter a number from 0 to 6.")

        save_data()
def analytics_menu():
    while True:
        print("\n--- Service Analytics ---")
        print("1. Top 3 serviced models")
        print("2. Total revenue")
        print("3. Most popular service type")
        print("4. Average service cost")
        print("5. Brand-wise statistics")
        print("6. Top customers")
        print("0. Back to main menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            top_3_models()
        elif choice == "2":
            print("Total revenue: Rs.", total_revenue())
        elif choice == "3":
            most_popular_service()
        elif choice == "4":
            print("Average service cost: Rs.", average_cost())
        elif choice == "5":
            brand_statistics()
        elif choice == "6":
            top_customers()
        elif choice == "0":
            break
        else:
            print("Please enter a number from 0 to 6.")
def reports_menu():
    while True:
        print("\n--- Reports and Data ---")
        print("1. View bills")
        print("2. Pay bill")
        print("3. Monthly report")
        print("0. Back to main menu")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            show_bills()
        elif choice == "2":
            pay_bill()
        elif choice == "3":
            monthly_report()
        elif choice == "0":
            break
        else:
            print("Please enter a number from 0 to 3.")

        save_data()
def main_menu():
    while True:
        print("\n=== AutoCare Main Menu ===")
        print("1. Vehicle Management")
        print("2. Service Management")
        print("3. Service Analytics")
        print("4. Reports and Data")
        print("0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "1":
            vehicle_menu()
        elif choice == "2":
            service_menu()
        elif choice == "3":
            analytics_menu()
        elif choice == "4":
            reports_menu()
        elif choice == "0":
            print("Exiting...")
            break
        else:
            print("Please enter a number from 0 to 4.")

load_data()
main_menu()
