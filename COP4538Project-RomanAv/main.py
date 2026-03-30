from flask import Flask, render_template, request
from collections import deque
import heapq

app = Flask(__name__, template_folder='templates')


class Contact:
    def __init__(self, name, category_path, is_vip=False, priority=10):
        self.name = name
        self.category_path = category_path  # list of strings, e.g., ["Work", "Engineering"]
        self.is_vip = is_vip
        self.priority = priority  # 1 = highest priority

    def get_category_string(self):
        return " > ".join(self.category_path)

    def __str__(self):
        return self.name


class Node:
    def __init__(self, data):
        self.data = data  # Contact object
        self.next = None

class LinkedList:
    def __init__(self):
        self.head = None
    
    def append(self, contact):
        new_node = Node(contact)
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
        
        if self.head.data.name == name:
            self.head = self.head.next
            return True
        
        current = self.head
        while current.next:
            if current.next.data.name == name:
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


# Category Tree Node
class TreeNode:
    def __init__(self, name):
        self.name = name
        self.children = {}  # dict of name -> TreeNode
        self.contacts = []  # list of Contact objects

# Category Tree
class CategoryTree:
    def __init__(self):
        self.root = TreeNode("Root")  # root node
    
    def add_contact(self, contact):
        current = self.root
        for cat in contact.category_path:
            if cat not in current.children:
                current.children[cat] = TreeNode(cat)
            current = current.children[cat]
        current.contacts.append(contact)
    
    def remove_contact(self, contact):
        current = self.root
        for cat in contact.category_path:
            if cat not in current.children:
                return False
            current = current.children[cat]
        if contact in current.contacts:
            current.contacts.remove(contact)
            return True
        return False
    
    def get_all_contacts(self):
        contacts = []
        def traverse(node):
            contacts.extend(node.contacts)
            for child in node.children.values():
                traverse(child)
        traverse(self.root)
        return contacts
    
    def get_contacts_by_category(self):
        # Return a dict of category_path -> list of contacts
        result = {}
        def traverse(node, path):
            if node.contacts:
                result[" > ".join(path)] = node.contacts[:]
            for name, child in node.children.items():
                traverse(child, path + [name])
        traverse(self.root, [])
        return result


# BST Node
class BSTNode:
    def __init__(self, key):
        self.key = key  # category path string, e.g., "Work > Engineering"
        self.left = None
        self.right = None

# Binary Search Tree for categories
class BST:
    def __init__(self):
        self.root = None
    
    def insert(self, key):
        if not self.root:
            self.root = BSTNode(key)
        else:
            self._insert(self.root, key)
    
    def _insert(self, node, key):
        if key < node.key:
            if node.left:
                self._insert(node.left, key)
            else:
                node.left = BSTNode(key)
        elif key > node.key:
            if node.right:
                self._insert(node.right, key)
            else:
                node.right = BSTNode(key)
        # ignore duplicates
    
    def search(self, key):
        return self._search(self.root, key)
    
    def _search(self, node, key):
        if not node or node.key == key:
            return node
        if key < node.key:
            return self._search(node.left, key)
        return self._search(node.right, key)
    
    def inorder(self):
        result = []
        self._inorder(self.root, result)
        return result
    
    def _inorder(self, node, result):
        if node:
            self._inorder(node.left, result)
            result.append(node.key)
            self._inorder(node.right, result)


def quicksort_list(arr):
    if len(arr) <= 1:
        return arr
    pivot = arr[len(arr) // 2].name
    left = [x for x in arr if x.name < pivot]
    middle = [x for x in arr if x.name == pivot]
    right = [x for x in arr if x.name > pivot]
    return quicksort_list(left) + middle + quicksort_list(right)


def quicksort():
    global contacts_ll
    lst = contacts_ll.to_list()
    sorted_lst = quicksort_list(lst)
    contacts_ll.head = None
    for contact in sorted_lst:
        contacts_ll.append(contact)


def find_contact_by_id(contact_id: int) -> str:
    lst = contacts_ll.to_list()
    sorted_lst = quicksort_list(lst)
    if 1 <= contact_id <= len(sorted_lst):
        return sorted_lst[contact_id - 1].name
    return "Invalid contact ID"

contacts_ll = LinkedList()
category_tree = CategoryTree()
category_bst = BST()
vip_heap = []  # min-heap: (priority, name)
search_dict = {}  # name.lower() -> Contact
undo_stack = []
redo_queue = deque()

# Default categories
default_categories = [
    ["Work", "Engineering"],
    ["Work", "Marketing"],
    ["Personal", "Family"],
    ["Personal", "Friends"]
]

# Add default categories to BST
for cat in default_categories:
    cat_str = " > ".join(cat)
    category_bst.insert(cat_str)

initial_contacts = [
    Contact("Alice", ["Work", "Engineering"]),
    Contact("Bob", ["Work", "Marketing"]),
    Contact("Charlie", ["Personal", "Family"]),
    Contact("David", ["Personal", "Friends"]),
    Contact("Emma", ["Work", "Engineering"]),
    Contact("Frank", ["Work", "Marketing"]),
    Contact("Grace", ["Personal", "Family"]),
    Contact("Hannah", ["Personal", "Friends"]),
    Contact("Ivan", ["Work", "Engineering"]),
    Contact("Julia", ["Personal", "Friends"])
]

for contact in initial_contacts:
    contacts_ll.append(contact)
    category_tree.add_contact(contact)
    search_dict[contact.name.lower()] = contact

@app.route("/", methods=["GET", "POST"])
def index():
    global search_dict, undo_stack, redo_queue, category_tree, category_bst, vip_heap
    
    message = ""
    
    if request.method == "POST":
        action = request.form.get("action", "").strip()
        name = request.form.get("name", "").strip()
        
        if action == "add" and name:
            category_str = request.form.get("custom_category", "").strip() or request.form.get("category", "").strip()
            category_path = [c.strip() for c in category_str.split(">") if c.strip()]
            is_vip = request.form.get("is_vip") == "on"
            priority = int(request.form.get("priority", "10").strip()) if is_vip else 10
            
            contact = Contact(name, category_path, is_vip, priority)
            
            # Check if already exists
            if name.lower() in search_dict:
                message = "Contact already exists."
            else:
                undo_stack.append(("add", contact))
                redo_queue.clear()
                
                contacts_ll.append(contact)
                category_tree.add_contact(contact)
                category_bst.insert(" > ".join(category_path))
                search_dict[name.lower()] = contact
                if is_vip:
                    heapq.heappush(vip_heap, (priority, name))
                message = f"Contact added: {name}"
        
        elif action == "delete" and name:
            if name.lower() in search_dict:
                contact = search_dict[name.lower()]
                undo_stack.append(("delete", contact))
                redo_queue.clear()
                
                contacts_ll.remove(name)
                category_tree.remove_contact(contact)
                del search_dict[name.lower()]
                if contact.is_vip:
                    # Remove from heap - heapq doesn't have easy remove, so rebuild
                    vip_heap = [(p, n) for p, n in vip_heap if n != name]
                    heapq.heapify(vip_heap)
                message = f"Contact deleted: {name}"
            else:
                message = "Contact not found."
        
        elif action == "search" and name:
            if name.lower() in search_dict:
                contact = search_dict[name.lower()]
                message = f"Contact found: {contact.name} (Category: {contact.get_category_string()}, VIP: {contact.is_vip})"
            else:
                message = "The contact is not in the list"
        
        elif action == "undo":
            if undo_stack:
                prev_action, prev_data = undo_stack.pop()
                redo_queue.append((prev_action, prev_data))
                
                if prev_action == "add":
                    contact = prev_data
                    contacts_ll.remove(contact.name)
                    category_tree.remove_contact(contact)
                    del search_dict[contact.name.lower()]
                    if contact.is_vip:
                        vip_heap = [(p, n) for p, n in vip_heap if n != contact.name]
                        heapq.heapify(vip_heap)
                    message = f"Undone: Removed {contact.name}"
                elif prev_action == "delete":
                    contact = prev_data
                    contacts_ll.append(contact)
                    category_tree.add_contact(contact)
                    search_dict[contact.name.lower()] = contact
                    if contact.is_vip:
                        heapq.heappush(vip_heap, (contact.priority, contact.name))
                    message = f"Undone: Added back {contact.name}"
            else:
                message = "Nothing to undo."
        
        elif action == "redo":
            if redo_queue:
                prev_action, prev_data = redo_queue.popleft()
                undo_stack.append((prev_action, prev_data))
                
                if prev_action == "add":
                    contact = prev_data
                    contacts_ll.append(contact)
                    category_tree.add_contact(contact)
                    search_dict[contact.name.lower()] = contact
                    if contact.is_vip:
                        heapq.heappush(vip_heap, (contact.priority, contact.name))
                    message = f"Redone: Added {contact.name}"
                elif prev_action == "delete":
                    contact = prev_data
                    contacts_ll.remove(contact.name)
                    category_tree.remove_contact(contact)
                    del search_dict[contact.name.lower()]
                    if contact.is_vip:
                        vip_heap = [(p, n) for p, n in vip_heap if n != contact.name]
                        heapq.heapify(vip_heap)
                    message = f"Redone: Deleted {contact.name}"
            else:
                message = "Nothing to redo."
        
        elif action == "sort":
            quicksort()
            message = "Contacts sorted A–Z"
        
        elif action == "find_by_id":
            contact_id_str = request.form.get("contact_id", "").strip()
            if contact_id_str.isdigit():
                cid = int(contact_id_str)
                result = find_contact_by_id(cid)
                message = result
            else:
                message = "Invalid contact ID"
    
    # Prepare data for template
    current_contacts = contacts_ll.to_list()
    vip_contacts = [search_dict[n.lower()] for p, n in sorted(vip_heap)]
    category_contacts = category_tree.get_contacts_by_category()
    available_categories = category_bst.inorder()
    
    return render_template("index.html", message=message, contacts=current_contacts, vip_contacts=vip_contacts, category_contacts=category_contacts, available_categories=available_categories)

if __name__ == "__main__":
    app.run(debug=True)