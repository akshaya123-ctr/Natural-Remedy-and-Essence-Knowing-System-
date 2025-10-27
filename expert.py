from data_base import naturals_database
import maskpass
import smtplib, ssl, random, re
from tabulate import tabulate

db = naturals_database()
remedies_collection = db["remedies"]
expert_collection = db["experts"]
counters = db["counters"]

if not counters.find_one({"_id": "expert_id"}):
    counters.insert_one({"_id": "expert_id", "seq": 999})  
if not counters.find_one({"_id": "remedy_id"}):
    counters.insert_one({"_id": "remedy_id", "seq": 999})

def get_next_sequence(name):
    counter = counters.find_one_and_update(
        {"_id": name},
        {"$inc": {"seq": 1}},
        return_document=True
    )
    return counter["seq"]

def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def send_verification_email(receiver_email):
    otp = str(random.randint(100000, 999999))
    message = f"""Subject: Verify your account
              Your verification code is: {otp}"""

    sender_email = "naturalremedyandessenceknowing@gmail.com"
    password = "wcpj ceao mwqk zzkj"

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
        server.login(sender_email, password)
        server.sendmail(sender_email, receiver_email, message)

    return otp

def expert_module():
    while True:
        print("1: Register")
        print("2: Login")
        print("3: Exit")
        choice = int(input("Enter your choice: "))
        if choice == 1:
            expert_register()
        elif choice == 2:
            expert_login()
        elif choice == 3:
            print("Exiting...")
            return
        else:
            print("Enter a valid choice")

def expert_register():
    name = input("Enter your name : ")
    username = input("Enter a username : ")
    existing_user = expert_collection.find_one({"username": username})
    if existing_user:
        print("Username already exists! Please choose another one.")
        return
    while True:
        email = input("Enter your email : ")
        if not is_valid_email(email):
            print("Invalid email format. Try again.")
            continue
        existing_email = expert_collection.find_one({"email": email})
        if existing_email:
            print("Email already exists! Please choose another one.")
            continue
        break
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
    if expert_collection.find_one({"$or": [{"email": email}, {"username": username}]}):
        print("Expert already registered")
        return
    otp_sent = send_verification_email(email)
    otp_entered = input("Enter the verification code sent to your email: ")
    if otp_sent != otp_entered:
        print("Verification failed. Registration aborted.")
        return
    expert_id = get_next_sequence("expert_id")
    expert_collection.insert_one({
        "_id": expert_id,
        "name": name,
        "username": username,
        "email": email,
        "password": password,
        "is_verified": True,
        "is_approved": False
    })
    print(f"Successfully Registered. Your Expert ID is {expert_id}. Waiting for admin approval.")

def expert_login():
    print("Login")
    username = input("Enter your username: ")
    password = maskpass.askpass(prompt="Enter the password: ", mask="*")
    expert = expert_collection.find_one({"username": username, "password": password})
    if not expert:
        print("Invalid username or password")
        return
    if not expert.get("is_approved"):
        print("Your account is pending admin approval. You cannot login yet.")
        return
    print(f"Welcome {expert['name']}")
    expert_id = expert["_id"]
    expert_menu(expert_id)

def expert_menu(expert_id):
    while True:
        print("Share your remedies")
        print("1: Add Essence or Remedy")
        print("2: View remedy")
        print("3: Delete Remedy")
        print("4: Edit remedy")
        print("5: Exit")
        select = int(input("Enter the choice: "))
        if select == 1:
            add_remedy(expert_id)
        elif select == 2:
            view_remedy(expert_id)
        elif select == 3:
            delete_remedy(expert_id)
        elif select == 4:
            edit_remedy(expert_id)
        elif select == 5:
            print("Exiting expert menu...")
            break
        else:
            print("Enter a valid choice")

def add_remedy(expert_id):
    print("\nAdd Essence or Remedy")
    catnum = int(input("1: Skin Care \n2: Hair Care \n3: Illness \n4: Food \n5: Plants\nEnter category number: "))
    if catnum == 1:
        category = "Skin"
    elif catnum == 2:
        category = "Hair"
    elif catnum == 3:
        category = "Illness"
    elif catnum == 4:
        category = "Food"
    elif catnum == 5:
        category = "Plants"
    else:
        print("Invalid category")
        return
    name = input("Enter name of the remedy or essence: ")
    description = input("Write a small description or use of this product: ")
    remedy_id = get_next_sequence("remedy_id")

    if category == "Food":
        ingredients = input("Enter ingredients (comma-separated): ")
        benefits = input("Enter health benefits: ")
        preparation = input("Enter preparation steps: ")
        remedy = {
            "_id": remedy_id,
            "expert_id": expert_id,
            "name": name,
            "category": category,
            "description": description,
            "ingredients": ingredients,
            "benefits": benefits,
            "preparation": preparation,
            "status": "pending"
        }
    elif category == "Plants":
        how_to_grow = input("How to grow the plant: ")
        benefits = input("Enter the benefit of this plant: ")
        remedy = {
            "_id": remedy_id,
            "expert_id": expert_id,
            "name": name,
            "category": category,
            "description": description,
            "benefits": benefits,
            "how_to_grow": how_to_grow,
            "status": "pending"
        }
    else:
        ingredients = input("Enter ingredients (comma-separated): ")
        benefits = input("Enter benefits: ")
        preparation = input("Enter preparation steps: ")
        how_to_use = input("How to use: ")
        remedy = {
            "_id": remedy_id,
            "expert_id": expert_id,
            "name": name,
            "category": category,
            "description": description,
            "ingredients": ingredients,
            "benefits": benefits,
            "preparation": preparation,
            "how_to_use": how_to_use,
            "status": "pending"
        }
    remedies_collection.insert_one(remedy)
    print(f"Remedy added with ID {remedy_id} and waiting for admin approval.")

def view_remedy(expert_id):
    remedies = remedies_collection.find({"expert_id": expert_id})
    found = False
    for r in remedies:
        found = True
        category = r.get("category")
        if category == "Food":
            table = [
                ["Remedy ID", r["_id"]],
                ["Name", r["name"]],
                ["Category", r["category"]],
                ["Description", r["description"]],
                ["Ingredients", r["ingredients"]],
                ["Benefits", r["benefits"]],
                ["Preparation", r["preparation"]],
                ["Status", r["status"]]
            ]
        elif category == "Plants":
            table = [
                ["Remedy ID", r["_id"]],
                ["Name", r["name"]],
                ["Category", r["category"]],
                ["Description", r["description"]],
                ["How to Grow", r["how_to_grow"]],
                ["Benefits", r["benefits"]],
                ["Status", r["status"]]
            ]
        else:
            table = [
                ["Remedy ID", r["_id"]],
                ["Name", r["name"]],
                ["Category", r["category"]],
                ["Description", r["description"]],
                ["Ingredients", r["ingredients"]],
                ["Benefits", r["benefits"]],
                ["Preparation", r["preparation"]],
                ["How to Use", r["how_to_use"]],
                ["Status", r["status"]]
            ]
        print(tabulate(table, tablefmt="fancy_grid", stralign="left"))
    if not found:
        print("You haven't added any remedies yet.")
    return found

def delete_remedy(expert_id):
    print("1: Food")
    print("2: Plants")
    print("3: SkinCare")
    print("4: HairCare")
    print("5: Illness")
    print("6: Exit")
    select = int(input("Enter the selection: "))
    categories = {
        1: "Food",
        2: "Plants",
        3: "Skin",
        4: "Hair",
        5: "Illness"
    }
    if select == 6:
        return
    if select not in categories:
        print("Invalid selection")
        return
    chosen_category = categories[select]
    remedies = list(remedies_collection.find({"expert_id": expert_id, "category": chosen_category}))
    if not remedies:
        print(f"No remedies found in: {chosen_category}")
        return
    print(f"Remedies in category: {chosen_category}")
    for r in remedies:
        print(f"ID: {r['_id']} | Name: {r['name']}")
    try:
        remedy_id = int(input("Enter the Remedy ID to delete: "))
        result = remedies_collection.delete_one({"_id": remedy_id, "expert_id": expert_id})
        if result.deleted_count:
            print("Remedy deleted successfully.")
        else:
            print("Remedy not found or not yours.")
    except ValueError:
        print("Invalid Remedy ID format.")

def edit_remedy(expert_id):
    print("1: Food")
    print("2: Plants")
    print("3: SkinCare")
    print("4: HairCare")
    print("5: Illness")
    print("6: Exit")
    select = int(input("Enter the selection: "))
    categories = {
        1: "Food",
        2: "Plants",
        3: "Skin",
        4: "Hair",
        5: "Illness"
    }
    if select == 6:
        return
    if select not in categories:
        print("Invalid selection")
        return
    chosen_category = categories[select]
    remedies = list(remedies_collection.find({"expert_id": expert_id, "category": chosen_category}))
    if not remedies:
        print(f"No remedies found in: {chosen_category}")
        return
    print(f"Remedies in category: {chosen_category}")
    for r in remedies:
        print(f"ID: {r['_id']} | Name: {r['name']}")
    try:
        remedy_id = int(input("Enter the Remedy ID to edit: "))
    except ValueError:
        print("Invalid Remedy ID format.")
        return

    if chosen_category == "Food":
        print("1: name")
        print("2: description")
        print("3: ingredients")
        print("4: benefits")
        print("5: preparation")
        print("6: exit")
        select_edit = int(input("Enter the field to edit: "))
        updates = {}
        if select_edit == 1:
            updates["name"] = input("Enter the new name: ")
        elif select_edit == 2:
            updates["description"] = input("Enter the new description: ")
        elif select_edit == 3:
            updates["ingredients"] = input("Enter the new ingredients: ")
        elif select_edit == 4:
            updates["benefits"] = input("Enter the new benefits: ")
        elif select_edit == 5:
            updates["preparation"] = input("Enter the new preparation: ")
        elif select_edit == 6:
            return
        if updates:
            updates["status"] = "pending"
            remedies_collection.update_one({"_id": remedy_id}, {"$set": updates})
            print("Updated Successfully")

    elif chosen_category == "Plants":
        print("1: name")
        print("2: description")
        print("3: how to grow")
        print("4: benefits")
        print("5: exit")
        select_edit = int(input("Enter the field to edit: "))
        updates = {}
        if select_edit == 1:
            updates["name"] = input("Enter the new name: ")
        elif select_edit == 2:
            updates["description"] = input("Enter the new description: ")
        elif select_edit == 3:
            updates["how_to_grow"] = input("Enter the new how to grow steps: ")
        elif select_edit == 4:
            updates["benefits"] = input("Enter the new benefits: ")
        elif select_edit == 5:
            return
        if updates:
            updates["status"] = "pending"
            remedies_collection.update_one({"_id": remedy_id}, {"$set": updates})
            print("Updated Successfully")

    else:
        print("1: name")
        print("2: description")
        print("3: ingredients")
        print("4: benefits")
        print("5: preparation")
        print("6: how to use")
        print("7: exit")
        select_edit = int(input("Enter the field to edit: "))
        updates = {}
        if select_edit == 1:
            updates["name"] = input("Enter the new name: ")
        elif select_edit == 2:
            updates["description"] = input("Enter the new description: ")
        elif select_edit == 3:
            updates["ingredients"] = input("Enter the new ingredients: ")
        elif select_edit == 4:
            updates["benefits"] = input("Enter the new benefits: ")
        elif select_edit == 5:
            updates["preparation"] = input("Enter the new preparation: ")
        elif select_edit == 6:
            updates["how_to_use"] = input("Enter the new how to use: ")
        elif select_edit == 7:
            return
        if updates:
            updates["status"] = "pending"
            remedies_collection.update_one({"_id": remedy_id}, {"$set": updates})
            print("Updated Successfully")