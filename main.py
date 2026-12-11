from library import Library


def menu():
    library = Library()

    while True:
        print("\\n========== BOOK RESERVATION SYSTEM ==========")
        print("1. Add Member")
        print("2. View Members")
        print("3. Add Book")
        print("4. View Books")
        print("5. Reserve Book")
        print("6. Show Waiting List")
        print("7. Issue Book")
        print("8. Return Book")
        print("9. Cancel Reservation")
        print("10. Show Overdue Books")
        print("11. Member History")
        print("12. View Member's Borrowed Books")
        print("0. Exit")

        choice = input("Enter your choice: ").strip()

        try:
            if choice == "1":
                library.add_member(
                    input("Member ID: "), input("Name: "), input("Phone: ")
                )
            elif choice == "2":
                library.show_members()
            elif choice == "3":
                library.add_book(
                    input("Book ID: "), input("Title: "),
                    input("Author: "), int(input("Number of copies: "))
                )
            elif choice == "4":
                library.show_books()
            elif choice == "5":
                library.reserve_book(input("Member ID: "), input("Book ID: "))
            elif choice == "6":
                library.show_waiting_list(input("Book ID: "))
            elif choice == "7":
                library.issue_book(input("Member ID: "), input("Book ID: "))
            elif choice == "8":
                library.return_book(input("Member ID: "), input("Book ID: "))
            elif choice == "9":
                library.cancel_reservation(input("Member ID: "), input("Book ID: "))
            elif choice == "10":
                library.show_overdue()
            elif choice == "11":
                library.member_history(input("Member ID: "))
            elif choice == "12":
                library.show_member_borrowed(input("Member ID: "))
            elif choice == "0":
                library.save_data()
                print("Thank you for using the Library System.")
                break
            else:
                print("Invalid choice. Please select a valid option.")
        except (ValueError, TypeError) as error:
            print("Error:", error)
        except Exception as error:
            print("Unexpected error:", error)


if __name__ == "__main__":
    menu()
