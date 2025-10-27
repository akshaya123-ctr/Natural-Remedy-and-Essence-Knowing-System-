from user import user_module
from expert import expert_module
from admin import admin_module

def main_menu():
    print("Welcome To Natural Remedies and Essence Knowing System!")
    print("Here you can access vairous natural remedies for your issue.These natural remedies help you to stay healthy")
    print("1: User") 
    print("2: Expert")
    print("3: Admin")
    print("4: Exit") 
    choice=int(input("Enter your choice :- "))
    return choice

while True:
    choice = main_menu()
    if choice == 1:
        user_module()
    elif choice == 2:
        expert_module()
    elif choice == 3:
        admin_module()
    elif choice == 4:
        print("Bye....,Stay Healthy.....")
        break
    else:
        ("Enter a valid option")
