"""
main.py - Waschtracker (Laundry Assistant) : the main menu.
Author : Wong Zi Quan (26WMD09464)
Run this file to start the whole app:  python main.py
"""

from tkinter import*
from tkinter import messagebox
from models import DataFileError
from customer_gui import CustomerGUI
from order_gui import LaundryOrderModule
# import others' GUI



class MainApplication:
    def __init__(self,window):
        self.window = window
        window.title("Waschtracker")
        window.config(bg="#CDE1FF")
        Label(window,bg="#CDE1FF", text="Waschtracker", font=("Comfortaa", 30, "bold")).pack(padx=40, pady=(20,0))
        Label(window,bg="#CDE1FF", text="Laundry Assistant", font=("Arial", 10,"italic")).pack(pady=(0,15))
        Button(window,text="1. Customers",bg="#246EC4",fg="#FFFFFF",font=("",10,"bold"), width=25, height=2, command = lambda:self.open_module(CustomerGUI)).pack(pady=5)
        Button(window,text="2. Orders",bg="#2569E7", fg="#FFFFFF",font=("", 10,"bold"), width=25, height=2, command = lambda:self.open_module(LaundryOrderModule)).pack(pady=5)
        Button(window,text="3. Order Status",bg="#2552E7", fg="#FFFFFF",font=("",10,"bold"),width=25, height=2,command = lambda:self.open_module(StatusModel)).pack(pady=5)
        Button(window,text="4. Payments",bg="#3225E7", fg="#FFFFFF",font=("",10,"bold"),width=25, height=2, command = lambda:self.open_module(Payment)).pack(pady=5)
        Button(window,text="5. Report & Summary",bg="#4F25E7", fg="#FFFFFF",font=("",10,"bold"),width=25, height=2, command = lambda:self.open_module(SummaryOrderModel)).pack(pady=5)
        Button(window, text="Exit",bg="#000000", fg="#FFFFFF",font=("",10,"bold"), width=25, height =2,command=window.destroy).pack(pady=(6,20))

    def open_module(self,gui_class):
        """ This function runs other gui classes. """
        module_window = Toplevel(self.window)
        try:
            gui_class(module_window)
        except DataFileError as e: # File error handling
            module_window.destroy()
            messagebox.showerror("Waschtracker", str(e)) 
            return
        module_window.grab_set() # Limits the app to 1 window at a time.


if __name__ == "__main__":
    window = Tk()
    MainApplication(window)
    window.mainloop()
