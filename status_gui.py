"""
status_gui.py - Status Tracking screen.
Author : <your name> (<student ID>)
Run    : python status_gui.py
"""
from tkinter import *
from tkinter import messagebox

from models import STATUSES, DataFileError, StatusModel

LIST_FONT = ("Courier New", 10)
COLOURS = {"Pending": "darkorange3", "In Progress": "blue",
           "Ready": "green4", "Completed": "gray40"}


class StatusGUI:
    def __init__(self, window):
        self.__window = window
        self.__model = StatusModel()
        self.__shown = []                       # orders currently in the Listbox
        self.__keyword = StringVar()
        self.__filter = StringVar(value="All")

        window.title("Laundry Assistant - Status Tracking")
        Label(window, text="Status Tracking", font=("Arial", 16, "bold")).pack(pady=8)

        # search and filter bar
        bar = Frame(window, padx=10)
        bar.pack(fill=X)
        Label(bar, text="Order ID:").pack(side=LEFT)
        entry = Entry(bar, textvariable=self.__keyword, width=10)
        entry.pack(side=LEFT, padx=4)
        entry.bind("<Return>", lambda event: self.search())
        Button(bar, text="Search", width=10, command=self.search).pack(side=LEFT)
        Button(bar, text="Show All", width=10, command=self.show_all).pack(side=LEFT, padx=4)
        Label(bar, text="Status:").pack(side=LEFT, padx=(15, 0))
        OptionMenu(bar, self.__filter, "All", *STATUSES,
                   command=lambda value: self.show_list()).pack(side=LEFT)

        # order list
        body = Frame(window, padx=10, pady=8)
        body.pack(fill=BOTH, expand=True)
        left = Frame(body)
        left.pack(side=LEFT, fill=BOTH, expand=True)
        header = f"{'Order':<7}{'Customer':<18}{'Service':<10}Status"
        Label(left, text=header, font=LIST_FONT, anchor=W).pack(fill=X)
        self.__listbox = Listbox(left, width=50, height=14, font=LIST_FONT,
                                 exportselection=False)
        self.__listbox.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar = Scrollbar(left, command=self.__listbox.yview)
        scrollbar.pack(side=LEFT, fill=Y)
        self.__listbox.config(yscrollcommand=scrollbar.set)
        self.__listbox.bind("<<ListboxSelect>>", lambda event: self.show_details())

        # details panel
        right = LabelFrame(body, text="Order details", padx=10, pady=10)
        right.pack(side=LEFT, fill=Y, padx=(10, 0))
        self.__details = Label(right, justify=LEFT, anchor=NW, width=28, height=12)
        self.__details.pack()
        self.__update_button = Button(right, width=24, command=self.update_status)
        self.__update_button.pack(pady=3)
        Button(right, text="Customer Status Info", width=24,
               command=self.customer_info).pack()

        self.__summary = Label(window, pady=6)
        self.__summary.pack()
        self.show_list()

    def show_list(self, select_id=None):
        """Reload the data and redraw the list. Returns False if loading failed."""
        try:
            self.__model.refresh()
        except (DataFileError, OSError) as error:
            messagebox.showerror("File error", str(error), parent=self.__window)
            return False
        self.__shown = self.__model.filter_orders(self.__filter.get(), self.__keyword.get())
        self.__listbox.delete(0, END)
        for index, order in enumerate(self.__shown):
            name = self.__model.customer_name(order)
            self.__listbox.insert(END, f"{order.get_id():<7}{name[:16]:<18}"
                                       f"{order.service:<10}{order.status}")
            self.__listbox.itemconfig(index, fg=COLOURS.get(order.status, "black"))
            if order.get_id() == select_id:
                self.__listbox.selection_set(index)
        counts = self.__model.count_by_status()
        self.__summary["text"] = "   |   ".join(f"{s}: {n}" for s, n in counts.items())
        self.show_details()
        return True

    def selected_order(self):
        selection = self.__listbox.curselection()
        return self.__shown[selection[0]] if selection else None

    def show_details(self):
        order = self.selected_order()
        if order is None:
            self.__details["text"] = "Select an order from the list."
            self.__update_button.config(text="Update Status", state=DISABLED)
            return
        self.__details["text"] = (
            f"Order   : {order.get_id()}\n"
            f"Customer: {self.__model.customer_name(order)}\n"
            f"Service : {order.service}\n"
            f"Weight  : {order.weight} kg\n"
            f"Payment : {order.PAYMENT_STATUS}\n\n"
            + self.__model.progress_text(order.status))
        new_status = self.__model.next_status(order.status)
        if new_status:
            self.__update_button.config(text="Mark as " + new_status, state=NORMAL)
        else:
            self.__update_button.config(text="No further update", state=DISABLED)

    def search(self):
        self.__filter.set("All")
        if self.show_list() and self.__keyword.get().strip():
            if self.__shown:
                self.__listbox.selection_set(0)
                self.show_details()
            else:
                messagebox.showinfo("Search", "Order not found.", parent=self.__window)

    def show_all(self):
        self.__keyword.set("")
        self.__filter.set("All")
        self.show_list()

    def update_status(self):
        order = self.selected_order()
        if order is None:
            return
        new_status = self.__model.next_status(order.status)
        if not messagebox.askyesno("Confirm", f"Mark {order.get_id()} as {new_status}?",
                                   parent=self.__window):
            return
        try:
            error = self.__model.advance_status(order.get_id())
        except (DataFileError, OSError) as problem:
            error = str(problem)
        if error:
            messagebox.showerror("Update failed", error, parent=self.__window)
        self.show_list(order.get_id())

    def customer_info(self):
        order = self.selected_order()
        if order is None:
            messagebox.showwarning("No order", "Select an order first.", parent=self.__window)
            return
        if order.status == "Ready":
            note = "Your laundry is ready for collection."
        elif order.status == "Completed":
            note = "This order is completed. Thank you!"
        else:
            note = "Your laundry is not ready yet."
        messagebox.showinfo("Order Status",
                            f"Order {order.get_id()} ({order.service})\n"
                            f"Status: {order.status}\n\n{note}", parent=self.__window)


if __name__ == "__main__":
    root = Tk()
    try:
        StatusGUI(root)
    except (DataFileError, OSError) as error:
        messagebox.showerror("File error", str(error))
        root.destroy()
    else:
        root.mainloop()
