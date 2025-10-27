from data_base import naturals_database
import maskpass
from datetime import datetime
import tabulate
import smtplib, ssl, random, re

db = naturals_database()
user_collection = db["users"]
remedies_collection = db["remedies"]
feedback_collection = db["feedback"]
counters = db["counters"]

if not counters.find_one({"_id": "user_id"}):
    counters.insert_one({"_id": "user_id", "seq": 999})
if not counters.find_one({"_id": "remedy_id"}):
    counters.insert_one({"_id": "remedy_id", "seq": 999})

def get_next_sequence(name):
    counter = counters.find_one_and_update(
        {"_id": name},
        {"$inc": {"seq": 1}},
        return_document=True
    )
    return counter["seq"]


def user_module():
    while True:
        print("\n=== Main Menu ===")
        print("1: User Register")
        print("2: User Login")
        print("3: Exit")
        try:
            choice = int(input("Enter your choice (1-3): "))
            if choice == 1:
                user_register()
            elif choice == 2:
                user_login()
            elif choice == 3:
                print("Thank you for visiting Natural Remedies!")
                return
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")


def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def send_verification_email(receiver_email):
    otp = str(random.randint(100000, 999999))
    message = f"""Subject: Verify your account
              Your verification code is: {otp}"""

    sender_email = "naturalremedyandessenceknowing@gmail.com"
    password = "wcpj ceao mwqk zzkj"  # app password

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, message)
    return otp


def user_register():
    name = input("Enter your name : ")
    username = input("Enter a username : ")
    existing_user = user_collection.find_one({"username": username})
    if existing_user:
        print("Username already exists! Please choose another one.")
        return
    while True:
        email = input("Enter your email : ")
        if is_valid_email(email):
            break
        else:
            print("Invalid email format. Try again.")
    existing_email = user_collection.find_one({"email": email})
    if existing_email:
        print("Email already exists! Please choose another one.")
        return
    while True:
        password = maskpass.askpass(prompt="Enter password (minimum 8 characters): ", mask="*")
        if len(password) < 8:
            print("Password must be at least 8 characters long.")
            continue
        re_password = maskpass.askpass(prompt="Enter the password again: ", mask="*")
        if password != re_password:
            print("Passwords do not match. Try again.")
            continue
        break

    otp_sent = send_verification_email(email)
    otp_entered = input("Enter the verification code sent to your email: ")
    if otp_sent != otp_entered:
        print("Verification failed. Registration aborted.")
        return

    user_id = get_next_sequence("user_id")
    user_collection.insert_one({
        "_id": user_id,
        "name": name,
        "username": username,
        "email": email,
        "password": password,
        "favorites": []
    })
    print(f"Successfully Registered! Your User ID is {user_id}")
    user_login()


def user_login():
    username = input("Enter username: ").strip()
    password = maskpass.askpass("Enter password: ", mask="*")
    user = user_collection.find_one({"username": username})
    if user and user["password"] == password:
        print(f"\nWelcome back, {username}!")
        user_dashboard(username)
    else:
        print("Invalid username or password!")


def user_dashboard(username):
    while True:
        print("\n=== User Dashboard ===")
        print("1: View Profile")
        print("2: Search Remedies")
        print("3: Exit")
        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                if view_profile(username):  
                    return  
            elif choice == 2:
                search_remedies(username)
            elif choice == 3:
                print("Returning to Main Menu...\n")
                return 
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a valid number.")


def view_profile(username):
    user = user_collection.find_one({"username": username})
    print("\n=== Profile Information ===")
    print(f"User ID: {user['_id']}")
    print(f"Username: {user['username']}")
    print(f"Email: {user['email']}")
    while True:
        print("1: Favorites")
        print("2: Give Feedback")
        print("3: Back")
        print("4: Logout")
        try:
            choice = int(input("Enter your choice: "))
            if choice == 1:
                favorites(username)
            elif choice == 2:
                give_feedback(username)
            elif choice == 3:
                return False   
            elif choice == 4:
                print("Logging out...\n")
                return True   
            else:
                print("Invalid choice. Please select 1-4.")
        except ValueError:
            print("Please enter a valid number.")


def search_remedies(username):
    print("\n=== Search Remedies ===")
    print("1: Search by Category")
    print("2: Search by Name")
    print("3: Search by id")
    print("4: Back")
    try:
        choice = int(input("Enter your choice (1-3): "))
        if choice == 1:
            search_by_category(username)
        elif choice == 2:
            search_by_name(username)
        elif choice==3:
            search_by_id(username)
        elif choice == 4:
            return
        else:
            print("Invalid choice.")
    except ValueError:
        print("Please enter a valid number.")


def search_by_id(username):
    try:
        remedy_id = int(input("Enter Remedy ID: "))
        remedy = remedies_collection.find_one({"_id": remedy_id, "status": "approved"})
        if not remedy:
            print("No remedy found with this ID.")
            return

        category = remedy["category"]
        if category == "Food":
            headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "Preparation"]
            table_data = [[
                str(remedy["_id"]),
                remedy["name"],
                remedy["description"],
                remedy["ingredients"],
                remedy["benefits"],
                remedy["preparation"]
            ]]
        elif category == "Plants":
            headers = ["ID", "Name", "Description", "How to Grow", "Benefits"]
            table_data = [[
                str(remedy["_id"]),
                remedy["name"],
                remedy["description"],
                remedy["how_to_grow"],
                remedy["benefits"]
            ]]
        else:  
            headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "How to Use"]
            table_data = [[
                str(remedy["_id"]),
                remedy["name"],
                remedy["description"],
                remedy["ingredients"],
                remedy["benefits"],
                remedy["how_to_use"]
            ]]

        print("\n=== Remedy Details ===")
        print(tabulate.tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

        user = user_collection.find_one({"username": username})
        if remedy_id in user.get("favorites", []):
            choice = input("\nThis remedy is in your favorites. Do you want to unfavorite it? (y/n): ").strip().lower()
            if choice == "y":
                user_collection.update_one({"username": username}, {"$pull": {"favorites": remedy_id}})
                print(f"Remedy '{remedy['name']}' removed from favorites.")
        else:
            choice = input("\nDo you want to add this remedy to favorites? (y/n): ").strip().lower()
            if choice == "y":
                user_collection.update_one({"username": username}, {"$addToSet": {"favorites": remedy_id}})
                print(f"Remedy '{remedy['name']}' added to favorites!")

    except ValueError:
        print("Invalid ID format.")


def search_by_category(username):
    print("\nSelect Category:")
    print("1: Skin Care")
    print("2: Hair Care")
    print("3: Illness")
    print("4: Food")
    print("5: Plants")
    try:
        choice = int(input("Enter category number (1-5): "))
        categories = {1: "Skin", 2: "Hair", 3: "Illness", 4: "Food", 5: "Plants"}
        if choice in categories:
            display_remedies({"category": categories[choice], "status": "approved"}, username)
        else:
            print("Invalid category number.")
    except ValueError:
        print("Please enter a valid number.")


def search_by_name(username):
    name = input("Enter remedy name to search: ")
    query = {"name": {"$regex": name, "$options": "i"}, "status": "approved"}
    display_remedies(query, username)


def display_remedies(query, username=None):
    remedies = remedies_collection.find(query)
    remedies_list = list(remedies)
    if not remedies_list:
        print("No remedies found.")
        return
    for category in ["Food", "Plants", "Skin", "Hair", "Illness"]:
        category_remedies = [r for r in remedies_list if r["category"] == category]
        if category_remedies:
            print(f"\n=== {category} Remedies ===")
            if category == "Food":
                headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "Preparation"]
                table_data = [[
                    str(r["_id"]),
                    r["name"],
                    r["description"][:100] + "..." if len(r["description"]) > 100 else r["description"],
                    r["ingredients"][:100] + "..." if len(r["ingredients"]) > 100 else r["ingredients"],
                    r["benefits"][:100] + "..." if len(r["benefits"]) > 100 else r["benefits"],
                    r["preparation"][:100] + "..." if len(r["preparation"]) > 100 else r["preparation"]
                ] for r in category_remedies]
            elif category == "Plants":
                headers = ["ID", "Name", "Description", "How to Grow", "Benefits"]
                table_data = [[
                    str(r["_id"]),
                    r["name"],
                    r["description"][:100] + "..." if len(r["description"]) > 100 else r["description"],
                    r["how_to_grow"][:100] + "..." if len(r["how_to_grow"]) > 100 else r["how_to_grow"],
                    r["benefits"][:100] + "..." if len(r["benefits"]) > 100 else r["benefits"]
                ] for r in category_remedies]
            else:
                headers = ["ID", "Name", "Description", "Ingredients", "Benefits", "How to Use"]
                table_data = [[
                    str(r["_id"]),
                    r["name"],
                    r["description"][:100] + "..." if len(r["description"]) > 100 else r["description"],
                    r["ingredients"][:100] + "..." if len(r["ingredients"]) > 100 else r["ingredients"],
                    r["benefits"][:100] + "..." if len(r["benefits"]) > 100 else r["benefits"],
                    r["how_to_use"][:100] + "..." if len(r["how_to_use"]) > 100 else r["how_to_use"]
                ] for r in category_remedies]

            print(tabulate.tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

    if username:
        remedy_id = input("\nEnter Remedy ID to favorite (or press Enter to skip): ").strip()
        if remedy_id:
            try:
                remedy_id = int(remedy_id)
                remedy = remedies_collection.find_one({"_id": remedy_id})
                if not remedy:
                    print("Invalid Remedy ID.")
                    return
                user = user_collection.find_one({"username": username})
                if remedy_id in user.get("favorites", []):
                    user_collection.update_one(
                        {"username": username},
                        {"$pull": {"favorites": remedy_id}}
                    )
                    print(f"Remedy '{remedy['name']}' removed from favorites.")
                else:
                    user_collection.update_one(
                        {"username": username},
                        {"$addToSet": {"favorites": remedy_id}}
                    )
                    print(f"Remedy '{remedy['name']}' added to favorites!")
            except Exception:
                print("Invalid Remedy ID format.")


def give_feedback(username):
    print("\n=== Feedback Submission ===")
    feedback = input("Enter your feedback: ")

    feedback_doc = {
        "username": username,
        "feedback": feedback,
        "date": datetime.now()
    }
    feedback_collection.insert_one(feedback_doc)

    print(f"Thank you {username}, for your feedback!")
    print("Feedback:", feedback)


def favorites(username):
    print("\n=== Your Favorite Remedies ===")
    user = user_collection.find_one({"username": username})
    favorite_ids = user.get("favorites", [])

    if not favorite_ids:
        print("You don't have any favorites yet.")
        return
    remedies = remedies_collection.find({"_id": {"$in": favorite_ids}})
    remedies_list = list(remedies)
    if not remedies_list:
        print("No favorite remedies found.")
        return
    headers = ["ID", "Name", "Category", "Benefits"]
    table_data = [[
        str(r["_id"]),
        r["name"],
        r["category"],
        r["benefits"][:80] + "..." if len(r["benefits"]) > 80 else r["benefits"]
    ] for r in remedies_list]
    print(tabulate.tabulate(table_data, headers=headers, tablefmt="fancy_grid"))

    choice = input("\nEnter Remedy ID to unfavorite (or press Enter to skip): ").strip()
    if choice:
        try:
            choice = int(choice)
            if choice in favorite_ids:
                remedy = remedies_collection.find_one({"_id": choice})
                user_collection.update_one({"username": username}, {"$pull": {"favorites": choice}})
                print(f"Remedy '{remedy['name']}' removed from favorites.")
            else:
                print("This remedy is not in your favorites.")
        except ValueError:
            print("Invalid Remedy ID format.")



if __name__ == "__main__":
    user_module()