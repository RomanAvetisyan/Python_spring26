from flask import Flask, render_template, request
from collections import deque
import heapq

app = Flask(__name__, template_folder='templates')


class Contact:
    def __init__(self, name, category_path, is_vip=False, priority=10):
        self.name = name
        self.category_path = category_path
        self.is_vip = is_vip
        self.priority = priority
    def get_category_string(self):
        return " > ".join(self.category_path)

    def __str__(self):
        return self.name


class Node:
    def __init__(self, data):
        self.data = data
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


class TreeNode:
    def __init__(self, name):
        self.name = name
        self.children = {}
        self.contacts = []

# Category Tree
class CategoryTree:
    def __init__(self):
        self.root = TreeNode("Root")
    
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
        result = {}
        def traverse(node, path):
            if node.contacts:
                result[" > ".join(path)] = node.contacts[:]
            for name, child in node.children.items():
                traverse(child, path + [name])
        traverse(self.root, [])
        return result


class BSTNode:
    def __init__(self, key):
        self.key = key 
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
        # ignore dups
    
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
vip_heap = []  
search_dict = {}
undo_stack = []
redo_queue = deque()

# Default categories
default_categories = [
    ["Work", "Engineering"],
    ["Work", "Marketing"],
    ["Personal", "Family"],
    ["Personal", "Friends"]
]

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


graph_unweighted = {
    "A": ["B", "D", "L"],
    "B": ["A", "C", "L"],
    "C": ["B", "E", "F", "D"],
    "D": ["A", "C", "I"],
    "E": ["L", "C", "F", "M"],
    "F": ["C", "E", "G", "M"],
    "G": ["F", "K", "N"],
    "H": ["I", "J", "G"],
    "I": ["D", "H"],
    "J": ["H", "K"],
    "K": ["G", "J"],
    "L": ["A", "B", "E", "M"],
    "M": ["L", "E", "F", "N"],
    "N": ["M", "G"],
}

graph_weighted = {
    "A": [("B", 15), ("D", 12), ("L", 10)],
    "B": [("A", 15), ("C",  1), ("L",  8)],
    "C": [("B",  1), ("D", 10), ("E", 17), ("F", 25)],
    "D": [("A", 12), ("C", 10), ("I", 22)],
    "E": [("C", 17), ("F", 30), ("L", 18), ("M", 18)],
    "F": [("C", 25), ("E", 30), ("G", 13), ("M", 35)],
    "G": [("F", 13), ("H", 40), ("K", 15), ("N",  5)],
    "H": [("G", 40), ("I", 12), ("J", 23)],
    "I": [("D", 22), ("H", 12)],
    "J": [("H", 23), ("K", 14)],
    "K": [("G", 15), ("J", 14)],
    "L": [("A", 10), ("B",  8), ("E", 18), ("M", 18)],
    "M": [("E", 18), ("F", 35), ("L", 18), ("N",  9)],
    "N": [("G",  5), ("M",  9)],
}

def bfs_shortest_path(graph, start, end):
    """
    Implements BFS to find the shortest path from start to end in an unweighted graph.
    Returns a string with the output.
    """
    output = []
    if start not in graph or end not in graph:
        output.append(f"Start node {start} or end node {end} not in graph.")
        return "\n".join(output)

    queue = deque([(start, [start])])
    visited = set([start])

    while queue:
        current, path = queue.popleft()

        new_discovered = []
        for neighbor in graph[current]:
            if neighbor not in visited:
                visited.add(neighbor)
                new_path = path + [neighbor]
                queue.append((neighbor, new_path))
                new_discovered.append(neighbor)

        if new_discovered:
            output.append(f"Step from {current}: Newly discovered nodes: {new_discovered}")

        if current == end:
            output.append(f"\nFinal shortest path from {start} to {end}: {' -> '.join(path)}")
            return "\n".join(output)

    output.append(f"No path found from {start} to {end}")
    return "\n".join(output)

def dijkstra_cheapest_path(graph, start, end):
    """
    Implements Dijkstra's algorithm to find the cheapest path from start to end in a weighted graph.
    Returns a string with the output.
    """
    output = []
    if start not in graph or end not in graph:
        output.append(f"Start node {start} or end node {end} not in graph.")
        return "\n".join(output), float('inf')

    pq = [(0, start, [start])]
    visited = set()
    costs = {node: float('inf') for node in graph}
    costs[start] = 0

    while pq:
        cost, current, path = heapq.heappop(pq)

        if current in visited:
            continue
        visited.add(current)

        output.append(f"Selecting node {current} with cost {cost}")

        if current == end:
            output.append(f"\nFinal cheapest path from {start} to {end}: {' -> '.join(path)}")
            output.append(f"Total cost: {cost}")
            return "\n".join(output)

        for neighbor, weight in graph[current]:
            if neighbor not in visited:
                new_cost = cost + weight
                if new_cost < costs[neighbor]:
                    costs[neighbor] = new_cost
                    new_path = path + [neighbor]
                    heapq.heappush(pq, (new_cost, neighbor, new_path))

    output.append(f"No path found from {start} to {end}")
    return "\n".join(output)

@app.route("/homework")
def homework():
    bfs_output = bfs_shortest_path(graph_unweighted, 'A', 'K')
    dijkstra_output = dijkstra_cheapest_path(graph_weighted, 'A', 'K')
    return render_template('homework.html', bfs_output=bfs_output, dijkstra_output=dijkstra_output)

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
            
            # Check if exist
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