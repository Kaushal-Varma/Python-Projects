import csv

from datetime import datetime



now = datetime.now()
time = now.strftime("%H: %M")
date = now.strftime("%d-%m-%Y")
def addExpense():
    date = input("What's the date (dd-mm-yyyy): ")
    category = input("What category does this expense come under (Eg., Housing, Transportation, Food, Healthcare, etc): ").strip().capitalize()
    amount = float(input("Expenditure incurred (in ₹): "))
    paid_by = input("Who is paying the amount: ").strip().capitalize()
    description = input("Description of expenditure: ")

    with open("expenses.csv", "a", newline="", encoding="utf-8") as file1:
        writer = csv.DictWriter(file1, fieldnames=["date","category","amount","paid_by", "description"])
        writer.writerow(
            {"date": date, 
            "category": category, 
            "amount": amount, 
            "paid_by": paid_by, 
            "description": description}
        )

    with open("audit.log", "a", encoding="utf-8") as file2:
        file2.write(f"[{date} {time}] Added ₹{amount} under {category}\n")

def budgetSplit():
    budgets = {}
    with open("budgets.csv","r",encoding="utf-8") as file1:
        read = csv.DictReader(file1)

        for row in read: budgets[row["category"].strip().capitalize()] = float(row["limit"])

    expenses = {}
    member_total = {}
    with open("expenses.csv", "r", encoding="utf-8") as file2:
        read = csv.DictReader(file2)
        for row in read:
            category = row["category"].strip().capitalize()
            amount = float(row["amount"])
            paid_by = row["paid_by"].strip().capitalize()
            if category in expenses:
                expenses[category] += amount
            else:
                expenses[category] = amount

            if paid_by in member_total:
                member_total[paid_by] += amount
            else:
                member_total[paid_by] = amount

    return budgets, expenses, member_total

def compareBudgetExpenses(expenses: dict, budgets: dict):
    for category, amount in expenses.items():
        if category in budgets:
            percent = (amount/budgets[category])*100
            if percent > 100:
                print("Expenditure over budget (",percent,")" )
            elif percent >= 80:
                print("Expenditure warning over 80% (",percent,")")
            else:
                print("Expenditure is within budget and under control (",percent,")")
        else:
            print("No budget set for this category (", category, ")")
        
def settlement(expenses: dict, member_total: dict):
    total = 0
    people = len(member_total)
    # Total calculation
    for category in expenses: total += expenses[category]
    try:
        fairShare = float(total/people)
    except ZeroDivisionError:
        return
        

    for person in member_total:
        balance = member_total[person] - fairShare
        if balance > 0: print(f"{person} must get ₹{balance}")
        elif balance < 0: print(f"{person} owes ₹{abs(balance)}")
        else: print(f"{person} has already settled the amount!")

def deleteOrEdit():
    with open("expenses.csv", "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        rows = []
        for row in reader: rows.append(row)

        for id, row in enumerate(rows[1:], start=1):
            print(f"{id} {row}")

        ch = input("Do you want to edit or delete (ed/del): ").strip().lower()
        choice = int(input("Select row number: "))

        if choice>=len(rows) or choice<1:
            print("Row does not exist")
            return

        match ch:
            case "del":
                selected = rows[choice]
                rows.pop(choice)

                with open("audit.log", "a",encoding="utf-8") as file1:
                    file1.write(f"[{date} {time}] Deleted {selected} in row{choice}\n")

            case "ed":
                to = int(input("Which field do you want to edit (date(1), category(2), amount(3), paid_by(4), description(5)): "))
                if to < 1 or to > 5:
                    print("Invalid field number.")
                    return
                selected = rows[choice][to - 1]
                edit = input("Enter updated value: ")
                if to == 3:
                    rows[choice][to - 1] = str(float(edit))
                elif to in (2, 4):
                    rows[choice][to - 1] = edit.strip().capitalize()
                else:
                    rows[choice][to - 1] = edit.strip()
                with open("audit.log", "a", encoding="utf-8") as file1:
                    file1.write(f"[{date} {time}] Edited {selected} to {rows[choice][to - 1]} in row {choice}\n")

        with open("expenses.csv", "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerows(rows)

def genSumReport(expenses: dict, budgets: dict, member_total: dict):

    with open("summary_report.txt", "w", encoding="utf-8") as file:
        file.write("======================================\n")
        file.write("FAMILY EXPENSE AND BUDGET EXPENDITURE\n")
        file.write("======================================\n")
        file.write(f"Date of Generation: {date}\n")
        file.write(f"Time of Generation: {time}\n\n")

        file.write("\n---- CATEGORY NAME: AMOUNT SPENT vs BUDGET LIMIT ----\n")
        for category,amount in expenses.items():
            file.write(f"{category}:      ")
            if category in budgets:
                percent = (amount/budgets[category])*100
                if percent>100:
                    file.write(f" ₹{amount}   || ₹{budgets[category]} [OVER BUDGET]\n")
                elif percent>=80:
                    file.write(f" ₹{amount}   || ₹{budgets[category]} [WARNING >80%]\n")
                else:
                    file.write(f" ₹{amount}   || ₹{budgets[category]} [EXPENSE UNDER CONTROL {percent}%]\n")
            else:
                file.write(f" ₹{amount}   || NO BUDGET SET\n")

        file.write("\n---- MEMBER CONTRIBUTIONS & SPLIT SETTLEMENT ----\n")

        total = 0
        people = len(member_total)

        for category in expenses: total += expenses[category]
        try:
            fairShare = float(total/people)
        except ZeroDivisionError:
            return

        if people == 0:
            file.write("No member expenses recorded.\n")
        else:
            for person, paid in member_total.items():
                balance = paid - fairShare
                if balance > 0:
                    status = f"Gets back ₹{balance}"
                elif balance < 0:
                    status = f"Owes ₹{abs(balance)}"
                else:
                    status = "Settled (₹0.00)"
                file.write(f"{person}: Paid ₹{paid} -> {status}\n")

        with open("audit.log", "a", encoding="utf-8") as file1:
            file1.write(f"[ {date} {time} ] Summary Report Generated\n")

        file.write("---- Summary Completed ----\n")

def main():

    while True:
        print("\n========  EXPENSE AND BUDGET SPLITTER  ========\n")
        print("1. Add Expense")
        print("2. View Budget status and View Settlement")
        print("3. Edit or Delete Expense")
        print("4. Generate Summary report")
        print("5. Exit")

        ch = int(input("Enter your choice: "))
        match ch:
            case 1: 
                addExpense()
                print()
            case 2:
                budgets, expenses, member_total = budgetSplit()
                compareBudgetExpenses(expenses, budgets)
                settlement(expenses, member_total)
                print()
            case 3: 
                deleteOrEdit()
                print()
            case 4: 
                budgets, expenses, member_total = budgetSplit()
                genSumReport(expenses, budgets, member_total)
                print()
            case 5:
                print("Thanks for using the app.")
                break
                print()
            case _: 
                print("Invalid choice please try again")
                print()

if __name__ == "__main__":
    main()