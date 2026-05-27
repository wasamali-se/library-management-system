import pymongo
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime


# MONGODB CONNECTION

try:
    client = pymongo.MongoClient("mongodb://localhost:27017/")
    db = client["LibraryDB_FinalTerm"]
    
    members_col = db["members"]
    books_col = db["books"]
    book_copies_col = db["book_copies"]
    loans_col = db["loans"]
    reservations_col = db["reservations"]
    
    
    if members_col.count_documents({}) == 0:
        members_col.insert_many([
            {"member_id": 201, "name": "Ali Raza", "email": "ali.raza@gmail.com", "phone": "0300-1234567", "address": "Gulberg, Lahore", "join_date": "2024-01-15", "membership_status": "Active"},
            {"member_id": 202, "name": "Sara Ahmed", "email": "sara.ahmed@yahoo.com", "phone": "0301-2345678", "address": "DHA, Karachi", "join_date": "2024-02-20", "membership_status": "Active"},
            {"member_id": 203, "name": "Bilal Khan", "email": "bilal.khan@gmail.com", "phone": "0302-3456789", "address": "F-10, Islamabad", "join_date": "2024-03-10", "membership_status": "Active"},
            {"member_id": 204, "name": "Fatima Ali", "email": "fatima.ali@hotmail.com", "phone": "0303-4567890", "address": "Model Town, Lahore", "join_date": "2024-04-05", "membership_status": "Active"},
            {"member_id": 205, "name": "Hamza Sheikh", "email": "hamza.sheikh@gmail.com", "phone": "0304-5678901", "address": "Gulshan, Karachi", "join_date": "2024-05-12", "membership_status": "Inactive"},
        ])
    
    if books_col.count_documents({}) == 0:
        books_col.insert_many([
            {"book_id": 1, "title": "Toba Tek Singh", "author": "Saadat Hasan Manto", "category": "Urdu Adab", "isbn": "9789693501405"},
            {"book_id": 2, "title": "Zavia", "author": "Ashfaq Ahmed", "category": "Urdu Adab", "isbn": "9789693519646"},
            {"book_id": 3, "title": "Raja Gidh", "author": "Bano Qudsia", "category": "Urdu Adab", "isbn": "9789693524220"},
            {"book_id": 4, "title": "The Reluctant Fundamentalist", "author": "Mohsin Hamid", "category": "English Fiction", "isbn": "9780143121701"},
            {"book_id": 5, "title": "Clean Code", "author": "Robert Martin", "category": "Computer Science", "isbn": "9780132350884"},
        ])
    
    if book_copies_col.count_documents({}) == 0:
        book_copies_col.insert_many([
            {"copy_id": 101, "book_id": 1, "barcode": "LHR-URD-001", "status": "Available"},
            {"copy_id": 102, "book_id": 1, "barcode": "LHR-URD-002", "status": "Loaned"},
            {"copy_id": 103, "book_id": 2, "barcode": "LHR-URD-003", "status": "Available"},
            {"copy_id": 104, "book_id": 3, "barcode": "LHR-URD-004", "status": "Available"},
            {"copy_id": 105, "book_id": 4, "barcode": "LHR-ENG-001", "status": "Available"},
            {"copy_id": 106, "book_id": 5, "barcode": "KHI-CS-001", "status": "Loaned"},
        ])
    
    if loans_col.count_documents({}) == 0:
        loans_col.insert_many([
            {"loan_id": 401, "member_id": 201, "member_name": "Ali Raza", "copy_id": 102, "book_title": "Toba Tek Singh", "loan_date": "2025-05-01", "due_date": "2025-05-15", "return_date": None},
            {"loan_id": 402, "member_id": 202, "member_name": "Sara Ahmed", "copy_id": 106, "book_title": "Clean Code", "loan_date": "2025-05-03", "due_date": "2025-05-17", "return_date": None},
        ])
    
    if reservations_col.count_documents({}) == 0:
        reservations_col.insert_many([
            {"reservation_id": 601, "book_id": 3, "member_id": 201, "member_name": "Ali Raza", "book_title": "Raja Gidh", "reservation_date": "2025-05-10", "status": "Pending", "expiry_date": "2025-06-10"},
            {"reservation_id": 602, "book_id": 4, "member_id": 202, "member_name": "Sara Ahmed", "book_title": "The Reluctant Fundamentalist", "reservation_date": "2025-05-12", "status": "Active", "expiry_date": "2025-06-12"},
            {"reservation_id": 603, "book_id": 1, "member_id": 203, "member_name": "Bilal Khan", "book_title": "Toba Tek Singh", "reservation_date": "2025-05-15", "status": "Active", "expiry_date": "2025-06-15"},
        ])
    
    print(" Connected to MongoDB successfully!")
    
except Exception as e:
    messagebox.showerror("MongoDB Error", f"Failed to connect to MongoDB:\n{str(e)}")
    exit()


def get_next_member_id():
    last_member = members_col.find_one(sort=[("member_id", -1)])
    return (last_member["member_id"] if last_member else 200) + 1

def get_valid_copy_ids():
    copies = book_copies_col.find({"status": "Available"})
    return [str(copy["copy_id"]) for copy in copies]

def get_valid_reservation_ids():
    reservations = reservations_col.find({"status": "Pending"})
    return [str(res["reservation_id"]) for res in reservations]


# INSERT 

def insert_member():
    name = simpledialog.askstring("Input", "Enter Member Name:")
    if not name: return
    email = simpledialog.askstring("Input", "Enter Email:")
    if not email: return
    phone = simpledialog.askstring("Input", "Enter Phone Number:")
    if not phone: return
    address = simpledialog.askstring("Input", "Enter Address:")
    if not address: return
    
    new_id = get_next_member_id()
    
    try:
        members_col.insert_one({
            "member_id": new_id,
            "name": name,
            "email": email,
            "phone": phone,
            "address": address,
            "join_date": datetime.now().strftime("%Y-%m-%d"),
            "membership_status": "Active"
        })
        messagebox.showinfo("Success", f"✓ Member '{name}' added successfully!\n\nMember ID: {new_id}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# UPDATE 

def update_book():
    valid_ids = get_valid_copy_ids()
    if not valid_ids:
        messagebox.showwarning("No Data", "No available book copies found!")
        return
    
    copy_id = simpledialog.askinteger("Input", 
        f"Enter Book Copy ID to mark as 'Lost'\n\nValid Copy IDs: {', '.join(valid_ids)}")
    
    if not copy_id: return
    if str(copy_id) not in valid_ids:
        messagebox.showerror("Error", f"Invalid Copy ID!\n\nValid: {', '.join(valid_ids)}")
        return
    
    try:
        book_copies_col.update_one({"copy_id": copy_id}, {"$set": {"status": "Lost"}})
        messagebox.showinfo("Success", f"✓ Book copy {copy_id} status updated to 'Lost'")
    except Exception as e:
        messagebox.showerror("Error", str(e))


# DELETE 
def delete_reservation():
    valid_ids = get_valid_reservation_ids()
    if not valid_ids:
        messagebox.showwarning("No Data", "No pending reservations found!")
        return
    
    reservation_id = simpledialog.askinteger("Input", 
        f"Enter Reservation ID to delete (Pending only)\n\nValid IDs: {', '.join(valid_ids)}")
    
    if not reservation_id: return
    if str(reservation_id) not in valid_ids:
        messagebox.showerror("Error", f"Invalid Reservation ID!\n\nValid: {', '.join(valid_ids)}")
        return
    
    try:
        reservations_col.delete_one({"reservation_id": reservation_id})
        messagebox.showinfo("Success", f"✓ Reservation {reservation_id} deleted successfully")
    except Exception as e:
        messagebox.showerror("Error", str(e))


# JOIN 

def show_join():
    try:
        loans = list(loans_col.find({"return_date": None}, {"_id": 0}))
        
        if not loans:
            messagebox.showinfo("No Data", "No loans found in database!")
            return
        
        result_window = tk.Toplevel()
        result_window.title("JOIN Query Results - Loans with Member & Book Details")
        result_window.geometry("850x500")
        result_window.configure(bg="#f0f0f0")
        
        style = ttk.Style()
        style.configure("Custom.Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Custom.Treeview.Heading", font=("Segoe UI", 11, "bold"))
        
        frame = tk.Frame(result_window, bg="#f0f0f0")
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tree = ttk.Treeview(frame, columns=("Loan ID", "Member Name", "Book Title", "Loan Date", "Due Date"), 
                           show="headings", style="Custom.Treeview")
        tree.heading("Loan ID", text="Loan ID")
        tree.heading("Member Name", text="Member Name")
        tree.heading("Book Title", text="Book Title")
        tree.heading("Loan Date", text="Loan Date")
        tree.heading("Due Date", text="Due Date")
        
        tree.column("Loan ID", width=80, anchor="center")
        tree.column("Member Name", width=160)
        tree.column("Book Title", width=280)
        tree.column("Loan Date", width=110, anchor="center")
        tree.column("Due Date", width=110, anchor="center")
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        for loan in loans:
            tree.insert("", tk.END, values=(
                loan.get("loan_id", ""),
                loan.get("member_name", ""),
                loan.get("book_title", ""),
                loan.get("loan_date", ""),
                loan.get("due_date", "")
            ))
        
        footer = tk.Frame(result_window, bg="#f0f0f0", height=40)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        count_label = tk.Label(footer, text=f"📊 Total Records: {len(loans)}", 
                               font=("Segoe UI", 10, "bold"), fg="#2c3e50", bg="#f0f0f0")
        count_label.pack(pady=8)
        
    except Exception as e:
        messagebox.showerror("Error", str(e))


# GROUP BY 

def show_groupby():
    try:
        pipeline = [
            {"$group": {"_id": "$member_name", "total_loans": {"$sum": 1}}},
            {"$sort": {"total_loans": -1}}
        ]
        results = list(loans_col.aggregate(pipeline))
        
        result_window = tk.Toplevel()
        result_window.title("GROUP BY Results - Total Loans per Member")
        result_window.geometry("550x500")
        result_window.configure(bg="#f0f0f0")
        
        style = ttk.Style()
        style.configure("Custom.Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Custom.Treeview.Heading", font=("Segoe UI", 11, "bold"))
        
        frame = tk.Frame(result_window, bg="#f0f0f0")
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tree = ttk.Treeview(frame, columns=("Member Name", "Total Loans"), 
                           show="headings", style="Custom.Treeview")
        tree.heading("Member Name", text="Member Name")
        tree.heading("Total Loans", text="Total Loans")
        
        tree.column("Member Name", width=320)
        tree.column("Total Loans", width=140, anchor="center")
        
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        total_loans_sum = 0
        for result in results:
            tree.insert("", tk.END, values=(result["_id"], result["total_loans"]))
            total_loans_sum += result["total_loans"]
        
        all_members = list(members_col.find({}, {"_id": 0, "name": 1}))
        member_with_loans = [r["_id"] for r in results]
        
        for member in all_members:
            if member["name"] not in member_with_loans:
                tree.insert("", tk.END, values=(member["name"], 0))
        
        total_members = len(all_members)
        avg_loans = total_loans_sum / total_members if total_members > 0 else 0
        
        footer = tk.Frame(result_window, bg="#f0f0f0", height=50)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        
        summary = f"📊 Total Members: {total_members}  |  📚 Total Loans: {total_loans_sum}  |  📈 Avg Loans per Member: {avg_loans:.2f}"
        summary_label = tk.Label(footer, text=summary, font=("Segoe UI", 10, "bold"), 
                                 fg="#2c3e50", bg="#f0f0f0")
        summary_label.pack(pady=10)
        
    except Exception as e:
        messagebox.showerror("Error", str(e))

# GUI 

root = tk.Tk()
root.title("📚 Library Management System")
root.geometry("600x600")
root.configure(bg="#e8f0f8")
root.resizable(False, False)

main_container = tk.Frame(root, bg="#e8f0f8")
main_container.pack(fill=tk.BOTH, expand=True)

# Header
header = tk.Frame(main_container, bg="#1a3a5c", height=120)
header.pack(fill=tk.X, side=tk.TOP)

title = tk.Label(header, text="📖 LIBRARY MANAGEMENT SYSTEM", 
                 font=("Segoe UI", 22, "bold"), bg="#1a3a5c", fg="white")
title.pack(pady=(35, 5))

subtitle = tk.Label(header, text="Database Application (MongoDB Version)", 
                    font=("Segoe UI", 11), bg="#1a3a5c", fg="#b8d4f0")
subtitle.pack()

# Button panel
btn_panel = tk.Frame(main_container, bg="#e8f0f8", relief=tk.FLAT)
btn_panel.pack(pady=40, padx=40, fill=tk.BOTH)

button_style = {
    "font": ("Segoe UI", 11, "bold"),
    "width": 35,
    "height": 2,
    "relief": tk.RAISED,
    "bd": 0,
    "cursor": "hand2"
}

btn1 = tk.Button(btn_panel, text=" 1. INSERT New Member", command=insert_member,
                 bg="#27ae60", fg="white", activebackground="#2ecc71", activeforeground="white", **button_style)
btn1.pack(pady=8, fill=tk.X)

btn2 = tk.Button(btn_panel, text=" 2. UPDATE Book Status (Mark as Lost)", command=update_book,
                 bg="#f39c12", fg="white", activebackground="#f1c40f", activeforeground="white", **button_style)
btn2.pack(pady=8, fill=tk.X)

btn3 = tk.Button(btn_panel, text=" 3. DELETE Reservation", command=delete_reservation,
                 bg="#e74c3c", fg="white", activebackground="#c0392b", activeforeground="white", **button_style)
btn3.pack(pady=8, fill=tk.X)

btn4 = tk.Button(btn_panel, text=" 4. JOIN (Loans with Member & Book)", command=show_join,
                 bg="#2980b9", fg="white", activebackground="#3498db", activeforeground="white", **button_style)
btn4.pack(pady=8, fill=tk.X)

btn5 = tk.Button(btn_panel, text=" 5. GROUP BY (Total Loans per Member)", command=show_groupby,
                 bg="#8e44ad", fg="white", activebackground="#9b59b6", activeforeground="white", **button_style)
btn5.pack(pady=8, fill=tk.X)

separator = tk.Frame(btn_panel, bg="#b0c4de", height=2)
separator.pack(pady=20, fill=tk.X)

exit_btn = tk.Button(btn_panel, text="🚪 EXIT", command=root.quit,
                     bg="#95a5a6", fg="white", activebackground="#7f8c8d", activeforeground="white",
                     font=("Segoe UI", 10, "bold"), width=20, height=1, relief=tk.RAISED, bd=0, cursor="hand2")
exit_btn.pack(pady=10)

footer = tk.Label(main_container, text="Library Management System © 2025 | MongoDB Backend",
                  font=("Segoe UI", 8), bg="#e8f0f8", fg="#7f8c8d")
footer.pack(side=tk.BOTTOM, pady=10)

root.mainloop()