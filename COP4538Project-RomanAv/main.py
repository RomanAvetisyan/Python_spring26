from flask import Flask, render_template, request
from collections import deque

app = Flask(__name__, template_folder='templates')


class Node:
    def __init__(self, data):
        self.data = data
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
    
    def append(self, name):
        new_node = Node(name)
        if not self.head:
            self.head = new_node
        else:
            current = self.head
            while current.next:
                current = current.next
            current.next = new_node
    
    def remove(self, name):
        if not self.head:
            return False
        
        if self.head.data == name:
            self.head = self.head.next
            return True
        
        current = self.head
        while current.next:
            if current.next.data == name:
                current.next = current.next.next
                return True
            current = current.next
        return False
    
    def to_list(self):
        result = []
        current = self.head
        while current:
            result.append(current.data)
            current = current.next
        return result


def quicksort_list(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    return quicksort_list(left) + middle + quicksort_list(right)


def quicksort():
    global contacts_ll
    lst = contacts_ll.to_list()
    sorted_lst = quicksort_list(lst)
    contacts_ll.head = None
    for name in sorted_lst:
        contacts_ll.append(name)


def find_contact_by_id(contact_id: int) -> str:
    lst = contacts_ll.to_list()
    sorted_lst = quicksort_list(lst)
    low, high = 0, len(sorted_lst) - 1
    target = contact_id
    while low <= high:
        mid = (low + high) // 2
        position = mid + 1
        if position == target:
            return sorted_lst[mid]
        elif position < target:
            low = mid + 1
        else:
            high = mid - 1
    return "Invalid contact ID"

contacts_ll = LinkedList()
initial_contacts = ["Alice", "Bob", "Charlie", "David", "Emma", "Frank", "Grace", "Hannah", "Ivan", "Julia"]

for contact in initial_contacts:
    contacts_ll.append(contact)

search_dict = {contact.lower(): contact for contact in initial_contacts}

undo_stack = []

redo_queue = deque()

@app.route("/", methods=["GET", "POST"])
def index():
    global search_dict, undo_stack, redo_queue
    
    message = ""
    
    if request.method == "POST":
        action = request.form.get("action", "").strip()
        name = request.form.get("name", "").strip()
        
        if action == "add" and name:
            undo_stack.append(("add", name))
            redo_queue.clear()
            
            contacts_ll.append(name)
            search_dict[name.lower()] = name
            message = f"Contact added: {name}"
        
        elif action == "delete" and name:
            if name.lower() in search_dict:#Check if contact exists
                original_name = search_dict[name.lower()]
                undo_stack.append(("delete", original_name))
                redo_queue.clear()
                
                contacts_ll.remove(original_name)
                del search_dict[name.lower()]
                message = f"Contact deleted: {original_name}"
            else:
                message = "Contact not found."
        
        elif action == "search" and name:
            if name.lower() in search_dict:
                message = f"Contact found: {search_dict[name.lower()]}"
            else:
                message = "The contact is not in the list"
        
        elif action == "undo":
            if undo_stack:
                prev_action, prev_name = undo_stack.pop()
                redo_queue.append((prev_action, prev_name))
                
                if prev_action == "add":
                    #Undo an add: remove the contact
                    contacts_ll.remove(prev_name)
                    del search_dict[prev_name.lower()]
                    message = f"Undone: Removed {prev_name}"
                elif prev_action == "delete":
                    #Undo a delete: add the contact back
                    contacts_ll.append(prev_name)
                    search_dict[prev_name.lower()] = prev_name
                    message = f"Undone: Added back {prev_name}"
            else:
                message = "Nothing to undo."
        
        elif action == "redo":
            if redo_queue:
                prev_action, prev_name = redo_queue.popleft()
                undo_stack.append((prev_action, prev_name))
                
                if prev_action == "add":
                    contacts_ll.append(prev_name)#  Redo an add
                    search_dict[prev_name.lower()] = prev_name
                    message = f"Redone: Added {prev_name}"
                elif prev_action == "delete":
                    contacts_ll.remove(prev_name)# Redo a delete
                    del search_dict[prev_name.lower()]
                    message = f"Redone: Deleted {prev_name}"
            else:
                message = "Nothing to redo."
        
        elif action == "sort":
            #perform quicksort on linked list
            quicksort()
            message = "Contacts sorted A–Z"
        
        elif action == "find_by_id":
            contact_id_str = request.form.get("contact_id", "").strip()
            if contact_id_str.isdigit():
                cid = int(contact_id_str)
                message = find_contact_by_id(cid)
            else:
                message = "Invalid contact ID"
    
   
    current_contacts = contacts_ll.to_list()#Get current contacts as a list
    
    return render_template("index.html", message=message, contacts=current_contacts)

if __name__ == "__main__":
    app.run(debug=True)