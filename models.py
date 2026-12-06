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
    def to_dict(self):
        pass

# ONE customer I need to register
class Customer(Record):
    def __init__(self,cust_id,name,contact):
        self.__cust_id = cust_id
        self.name = name
        self.contact = contact

    def get_id(self):
        return self._cust_id

    def to_dict(self):
        """ Translates (self) from an object to dictionary."""
        return {"id": self.__cust_id, "name": self.name, "contact": self.contact}

    def __str__(self):
        """ Translates (self) from an object to string format for printing"""
        return f"{self.__cust_id:<10}{self.name:<32}{self.contact}"
    
""" KHAI SIANG PUT ALL YOUR FUNCTION FOR ORDERS HERE （这边是你的底层逻辑) """
class Order(Record):
    """ The format for ONE order """
    def __init__(self,order_ID,customer_ID,weight,service,status):
        self.__order_ID = order_ID
        self.__customer_ID = customer_ID
        self.weight = weight
        self.service = service
        self.status = status

    def get_id(self):
        return self.__order_ID

    def to_dict(self):
        return {"order_ID": self.order_ID, "customer_ID" : self.customer_ID, 
                "weight" : self.weight, "service" : self.service, "status": self.status}

     
