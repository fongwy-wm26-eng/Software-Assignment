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
        Label(window, text="Waschtracker", font=("Comfortaa", 30, "bold")).pack(padx=40, pady=(20,0))
        Label(window, text="Laundry Assistant", font=("Arial", 10,"italic")).pack(pady=(0,15))
        Button(window,text="1. Customers", font=("",10), width=25, height=2, command = lambda:self.open_module(CustomerGUI)).pack(pady=5)
        Button(window,text="2. Orders", font=("", 10), width=25, height=2, command = lambda:self.open_module(LaundryOrderModule)).pack(pady=5)
        # Other Module Buttons here, MUST USE LAMBDA OR IT WILL AUTO OPEN MODULE ON BUTTON CREATION
        Button(window, text="Exit", font=("",10), width=25, height =2,command=window.destroy).pack(pady=(6,20))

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
