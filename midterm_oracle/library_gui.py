import oracledb
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


# DATABASE CONNECTION

username = "C##library_user"
password = "library123"
host = "localhost"
port = "1522"
service = "xe"
dsn = f"{host}:{port}/{service}"

def get_connection():
    return oracledb.connect(user=username, password=password, dsn=dsn)


def get_valid_copy_ids():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT copy_id FROM BOOK_COPY")
        ids = [str(row[0]) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return ids
    except:
        return []

def get_valid_reservation_ids():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT reservation_id FROM RESERVATION WHERE status = 'Pending'")
        ids = [str(row[0]) for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return ids
    except:
        return []


# INSERT 

def insert_member():
    name = simpledialog.askstring("Input", "Enter Member Name (max 100 characters):")
    if not name:
        return
    if len(name) > 100:
        messagebox.showerror("Error", "Name too long! Maximum 100 characters.")
        return
    
    email = simpledialog.askstring("Input", "Enter Email :\nExample: name@example.com")
    if not email:
        return
    if len(email) > 100:
        messagebox.showerror("Error", "Email too long!")
        return
    
    phone = simpledialog.askstring("Input", "Enter Phone Number:\nExample: 0300-1234567")
    if not phone:
        return
    if len(phone) > 20:
        messagebox.showerror("Error", "Phone too long! Maximum 20 characters.")
        return
    
    address = simpledialog.askstring("Input", "Enter Address :\nExample: Gulberg, Lahore")
    if not address:
        return
    if len(address) > 200:
        messagebox.showerror("Error", "Address too long! Maximum 200 characters.")
        return
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT MAX(member_id) FROM MEMBER")
        max_id = cursor.fetchone()[0]
        new_id = (max_id or 200) + 1
        
        cursor.execute("""
            INSERT INTO MEMBER (member_id, name, email, phone, address, join_date, membership_status)
            VALUES (:1, :2, :3, :4, :5, SYSDATE, 'Active')
        """, (new_id, name, email, phone, address))
        conn.commit()
        messagebox.showinfo("Success", f"✓ Member '{name}' added successfully!\n\nMember ID: {new_id}\nName: {name}\nEmail: {email}\nPhone: {phone}")
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Error", str(e))


# UPDATE 

def update_book():
    valid_ids = get_valid_copy_ids()
    if not valid_ids:
        messagebox.showwarning("No Data", "No book copies found in database!")
        return
    
    valid_range = f"Valid Copy IDs: {', '.join(valid_ids[:10])}"
    if len(valid_ids) > 10:
        valid_range += f" and {len(valid_ids) - 10} more..."
    
    copy_id = simpledialog.askinteger("Input", 
        f"Enter Book Copy ID to mark as 'Lost'\n\n{valid_range}\n\nCopy ID must be one of the numbers above:")
    
    if not copy_id:
        return
    
    if str(copy_id) not in valid_ids:
        messagebox.showerror("Error", f"Invalid Copy ID '{copy_id}'!\n\n{valid_range}")
        return
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE BOOK_COPY SET status = 'Lost' WHERE copy_id = :1", (copy_id,))
        conn.commit()
        messagebox.showinfo("Success", f"✓ Book copy {copy_id} status updated to 'Lost'")
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Error", str(e))


# DELETE (Reservation)

def delete_reservation():
    valid_ids = get_valid_reservation_ids()
    if not valid_ids:
        messagebox.showwarning("No Data", "No pending reservations found in database!")
        return
    
    valid_range = f"Valid Reservation IDs: {', '.join(valid_ids)}"
    
    reservation_id = simpledialog.askinteger("Input", 
        f"Enter Reservation ID to delete (Pending reservations only)\n\n{valid_range}\n\nReservation ID must be one of the numbers above:")
    
    if not reservation_id:
        return
    
    if str(reservation_id) not in valid_ids:
        messagebox.showerror("Error", f"Invalid Reservation ID '{reservation_id}'!\n\n{valid_range}")
        return
    
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM RESERVATION WHERE reservation_id = :1", (reservation_id,))
        conn.commit()
        messagebox.showinfo("Success", f"✓ Reservation {reservation_id} deleted successfully")
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Error", str(e))


# JOIN 

def show_join():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT l.loan_id, m.name, b.title, l.loan_date, l.due_date
            FROM LOAN l
            JOIN MEMBER m ON l.member_id = m.member_id
            JOIN BOOK_COPY bc ON l.copy_id = bc.copy_id
            JOIN BOOK b ON bc.book_id = b.book_id
        """)
        rows = cursor.fetchall()
        
        if not rows:
            messagebox.showinfo("No Data", "No loan records found in database!")
            cursor.close()
            conn.close()
            return
        
        result_window = tk.Toplevel()
        result_window.title("JOIN Query Results - Loans with Member & Book Details")
        result_window.geometry("850x500")
        result_window.configure(bg="#f0f0f0")
        
        # Style for treeview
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
        
        for row in rows:
            tree.insert("", tk.END, values=row)
        
        # Footer with count
        footer = tk.Frame(result_window, bg="#f0f0f0", height=40)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        count_label = tk.Label(footer, text=f"📊 Total Records: {len(rows)}", 
                               font=("Segoe UI", 10, "bold"), fg="#2c3e50", bg="#f0f0f0")
        count_label.pack(pady=8)
        
        cursor.close()
        conn.close()
    except Exception as e:
        messagebox.showerror("Error", str(e))


# GROUP BY 

def show_groupby():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT m.name, COUNT(l.loan_id) as total_loans
            FROM MEMBER m
            LEFT JOIN LOAN l ON m.member_id = l.member_id
            GROUP BY m.name
            ORDER BY total_loans DESC
        """)
        rows = cursor.fetchall()
        
        if not rows:
            messagebox.showinfo("No Data", "No members found in database!")
            cursor.close()
            conn.close()
            return
        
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
        for row in rows:
            tree.insert("", tk.END, values=row)
            if row[1]:
                total_loans_sum += row[1]
        
        total_members = len(rows)
        avg_loans = total_loans_sum / total_members if total_members > 0 else 0
        
        footer = tk.Frame(result_window, bg="#f0f0f0", height=50)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        
        summary = f"📊 Total Members: {total_members}  |  📚 Total Loans: {total_loans_sum}  |  📈 Avg Loans per Member: {avg_loans:.2f}"
        summary_label = tk.Label(footer, text=summary, font=("Segoe UI", 10, "bold"), 
                                 fg="#2c3e50", bg="#f0f0f0")
        summary_label.pack(pady=10)
        
        cursor.close()
        conn.close()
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


header = tk.Frame(main_container, bg="#1a3a5c", height=120)
header.pack(fill=tk.X, side=tk.TOP)


title = tk.Label(header, text="📖 LIBRARY MANAGEMENT SYSTEM", 
                 font=("Segoe UI", 22, "bold"), bg="#1a3a5c", fg="white")
title.pack(pady=(35, 5))

subtitle = tk.Label(header, text="Database Application", 
                    font=("Segoe UI", 11), bg="#1a3a5c", fg="#b8d4f0")
subtitle.pack()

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

# INSERT button
btn1 = tk.Button(btn_panel, text=" 1. INSERT New Member", command=insert_member,
                 bg="#27ae60", fg="white", activebackground="#2ecc71", activeforeground="white", **button_style)
btn1.pack(pady=8, fill=tk.X)

# UPDATE button
btn2 = tk.Button(btn_panel, text=" 2. UPDATE Book Status (Mark as Lost)", command=update_book,
                 bg="#f39c12", fg="white", activebackground="#f1c40f", activeforeground="white", **button_style)
btn2.pack(pady=8, fill=tk.X)

# DELETE button
btn3 = tk.Button(btn_panel, text=" 3. DELETE Reservation", command=delete_reservation,
                 bg="#e74c3c", fg="white", activebackground="#c0392b", activeforeground="white", **button_style)
btn3.pack(pady=8, fill=tk.X)

# JOIN button
btn4 = tk.Button(btn_panel, text=" 4. JOIN (Loans with Member & Book)", command=show_join,
                 bg="#2980b9", fg="white", activebackground="#3498db", activeforeground="white", **button_style)
btn4.pack(pady=8, fill=tk.X)

# GROUP BY button
btn5 = tk.Button(btn_panel, text=" 5. GROUP BY (Total Loans per Member)", command=show_groupby,
                 bg="#8e44ad", fg="white", activebackground="#9b59b6", activeforeground="white", **button_style)
btn5.pack(pady=8, fill=tk.X)


separator = tk.Frame(btn_panel, bg="#b0c4de", height=2)
separator.pack(pady=20, fill=tk.X)


exit_btn = tk.Button(btn_panel, text="🚪 EXIT", command=root.quit,
                     bg="#95a5a6", fg="white", activebackground="#7f8c8d", activeforeground="white",
                     font=("Segoe UI", 10, "bold"), width=20, height=1, relief=tk.RAISED, bd=0, cursor="hand2")
exit_btn.pack(pady=10)


footer = tk.Label(main_container, text="Library Management System © 2025 | Oracle DB Backend",
                  font=("Segoe UI", 8), bg="#e8f0f8", fg="#7f8c8d")
footer.pack(side=tk.BOTTOM, pady=10)

root.mainloop()