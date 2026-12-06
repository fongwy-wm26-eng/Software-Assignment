"""
models.py - entity classes and model classes for Laundry Asistant App.
Author : Wong Zi Quan (26WMD09464)
Rule   : NO tkinter in this file. Models store data and check rules; they never draw anything.
"""
import json
import os
from abc import ABC, abstractmethod

# File directory
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Custom error handling for failed file operations.
class DataFileError(Exception):
    """Raised when a JSON data file cannot be read or written."""

def clean_text(text):
        return " ".join(text.split())

"""
ENTITY classes : one object = one record
"""
# Abstract class (Restrictions)
class Record(ABC):
    @abstractmethod
    def get_id(self):
        pass

    @abstractmethod
    def to_dict(self):
        pass

    @abstractmethod
    def is_active(self):
        pass

    @abstractmethod
    def deactivate(self):
        pass

# ONE customer I need to register
class Customer(Record):
    def __init__(self,cust_id,name,contact,active=True):
        self.__cust_id = cust_id
        self.name = name
        self.contact = contact
        self.__active = active

    def get_id(self):
        return self.__cust_id

    def to_dict(self):
        """ Translates (self) from an object to dictionary."""
        return {"cust_id": self.__cust_id, "name": self.name, "contact": self.contact, "active": self.__active}

    def is_active(self):
        return self.__active

    def deactivate(self):
        self.__active = False

    def __str__(self):
        """ Translates (self) from an object to string format for printing"""
        return f"{self.__cust_id:<10}{self.name:<32}{self.contact}"

""" KHAI SIANG CAN TRY TO EDIT YOUR CODE INTO THIS CLASS, THIS IS FOR ONE order ONLY, you can refer my class above, very simmilar one. """
class Order(Record):
    """ The format for ONE order """
    def __init__(self,order_ID,customer_ID,weight,service,status="Pending",active=True):
        self.__order_ID = order_ID
        self.__customer_ID = customer_ID
        self.weight = weight
        self.service = service
        self.status = status
        self.__active = active

    def get_id(self):
        return self.__order_ID

    def to_dict(self):
        return {"order_ID": self.__order_ID, "customer_ID" : self.__customer_ID, 
                "weight" : self.weight, "service" : self.service, "status": self.status, "active": self.__active}

    def is_active(self):
        return self.__active

    def deactivate(self):
        self.__active = False



""" 
----------------------------------------------------------------- 
MODEL classes: the list of records, the rules, and the JSON file
-----------------------------------------------------------------
""" 
class JsonModel(ABC):
    """Abstract parent of every model: keeps a list of records and saves it in one JSON file."""

    def __init__(self, filename):
        self.__path = os.path.join(DATA_DIR, filename)              # private: only load() and save() use it
        self._records = [] # Single Underscore is purely Visual     # protected: child classes still can use it
        self.load()

    @abstractmethod
    def from_dict(self, d):
        """Translates one dictionary back into an object. Each child class must write this in their on way."""
        pass

    def get_all(self):
        """Return a copy of the list, so screens can't add or remove records behind the model's back."""
        return list(self._records)

    
    def get_active(self):
        """ Simmilar to get_all but only get active customers and puts them into a list."""
        active_list = []
        for record in self._records:
            if record.is_active():
                active_list.append(record)
        return active_list

    def load(self):
        """Read every record from the JSON file."""
        self._records = []
        try:
            with open(self.__path) as f:
                data = json.load(f)
            for d in data:
                self._records.append(self.from_dict(d))
        except FileNotFoundError:
            pass                        # first run: no file yet, so start with no records and let it continue
        except (json.JSONDecodeError, KeyError, TypeError):
            # don't start empty here: the next save would wipe out the user's data
            raise DataFileError(os.path.basename(self.__path) + " is damaged. Fix or remove it, then try again.")

    def save(self):
        """Write every record into the JSON file, replacing the old file."""
        data = []
        for record in self._records:
            data.append(record.to_dict())       # works for Subject AND Task: polymorphism
        try:
            os.makedirs(os.path.dirname(self.__path), exist_ok=True)
            with open(self.__path, "w") as f:
                json.dump(data, f, indent=2)
        except OSError:
            raise DataFileError("Could not save " + os.path.basename(self.__path) + ". Is it open in another program?")

    def find(self, record_id):
        """Return the record with this ID, or None if there is none."""
        for record in self._records:
            if record.get_id() == record_id:
                return record
        return None

    def add(self, record):
        self._records.append(record)
        self.save()

    def delete(self, record_id):
        """Soft deletes record with this ID. Return True if "Active" record was found."""
        record = self.find(record_id)
        if record is None or not record.is_active():
            return False
        record.deactivate()
        self.save()
        return True
    

"""================================= CLASSES FOR A LIST OF RECORDS (FILE) ================================="""

class CustomerModel(JsonModel):
    """ This is the rules for Customers FILE!!! """

    def __init__(self):
        super().__init__("customers.json")

    def from_dict(self,d):
        return  Customer(d["cust_id"], d["name"], d["contact"],d.get("active", True))

    def next_id(self):
        highest = 0
        for record in self._records:
            # Strips the "C" away
            num = int(record.get_id()[1:])
            if num > highest:
                highest = num
        next_num = highest + 1
        if next_num > 999:
            return None
        return f"C{next_num:03d}"

    # ONLY VALIDATES NAME AND CONTACT
    def validate(self,name,contact):
        if not name:
            return "Customer name cannot be empty."
        if not name.replace(" ","").isalpha():
            return "Customer name can only contain letters and spaces."
        if not contact:
            return "Contact field cannot be empty."
        # Checks both is number AND if the contact is between 9 and 11 digit long
        if not contact.isdigit() or not (9 <= len(contact) <= 11):
            return "Contact must be 9 to 11 digits."
        return ""

    def add_customer(self, name, contact):
        name = clean_text(name)
        # Removes dashes and spaces
        contact = clean_text(contact).replace("-","").replace(" ","")

        error = self.validate(name,contact)
        if error:
            return error

        new_id = self.next_id()
        if new_id is None:
            return "Maximum customer limit(999) reached."

        self.add(Customer(new_id,name,contact))
        return ""

    def update_customer(self,cust_id,name,contact):
        customer = self.find(cust_id)
        if not customer or not customer.is_active():
            return "Customer not found."

        name = clean_text(name)
        contact = clean_text(contact).replace("-","").replace(" ","")

        error = self.validate(name,contact)
        if error:
            return error

        customer.name = name
        customer.contact = contact
        self.save()
        return ""

    def delete_customer(self, cust_id):
        if not self.delete(cust_id):
            return "Customer not found."
        return ""

""" KHAI SIANG CAN TRY TO EDIT YOUR ORIGINAL CODE INTO THIS PART, THIS CLASS IS FOR MANIPULATING YOUR order.json FILE, NOT DATA"""
class OrderModel(JsonModel):
    
