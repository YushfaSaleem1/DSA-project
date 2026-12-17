"""
Hospital Management System
Data Structures Course Project

Problem: Hospitals face long waiting times, slow record lookup, and
poor emergency handling. This system manages patients efficiently
using data structures implemented from scratch.

Data structure     -> Used for
-------------------------------------------------------------
Linked List        -> Master list of all patient records
Hash Table         -> O(1) lookup of patient by ID
Binary Search Tree -> Search / alphabetical listing by name
Queue (FIFO)       -> Normal OPD (regular patients) queue
Priority Queue     -> Emergency triage (Min-Heap)
Stack              -> Undo last action
General Tree       -> Hospital department hierarchy
Graph              -> Hospital map, shortest path (Dijkstra)
Sorting + Binary   -> Sort patients by age/name, search by age
Search
"""
import heapq


# ---------------------------------------------------------------- Patient
class Patient:
    def __init__(self, pid, name, age, disease, severity=0):
        self.pid = pid
        self.name = name
        self.age = age
        self.disease = disease
        self.severity = severity  # 0 = normal, 1 (critical) .. 5 (mild)

    def __str__(self):
        return f"[{self.pid}] {self.name}, Age {self.age}, {self.disease}"


# ------------------------------------------------------------ Linked List
class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list holding every patient record."""

    def __init__(self):
        self.head = None
        self.size = 0

    def add(self, data):
        node = Node(data)
        if not self.head:
            self.head = node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = node
        self.size += 1

    def remove(self, pid):
        cur, prev = self.head, None
        while cur:
            if cur.data.pid == pid:
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                self.size -= 1
                return cur.data
            prev, cur = cur, cur.next
        return None

    def to_list(self):
        out, cur = [], self.head
        while cur:
            out.append(cur.data)
            cur = cur.next
        return out


# ------------------------------------------------------------- Hash Table
class HashTable:
    """Hash table with separate chaining."""

    def __init__(self, capacity=11):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]

    def _hash(self, key):
        return key % self.capacity

    def put(self, key, value):
        bucket = self.buckets[self._hash(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))

    def get(self, key):
        for k, v in self.buckets[self._hash(key)]:
            if k == key:
                return v
        return None

    def delete(self, key):
        bucket = self.buckets[self._hash(key)]
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                return True
        return False


# ------------------------------------------------------------------- BST
class BSTNode:
    def __init__(self, patient):
        self.patient = patient
        self.left = self.right = None


class BST:
    """Binary Search Tree keyed on lowercase patient name."""

    def __init__(self):
        self.root = None

    def insert(self, patient):
        self.root = self._insert(self.root, patient)

    def _insert(self, node, patient):
        if not node:
            return BSTNode(patient)
        if patient.name.lower() < node.patient.name.lower():
            node.left = self._insert(node.left, patient)
        else:
            node.right = self._insert(node.right, patient)
        return node

    def search(self, name):
        node = self.root
        name = name.lower()
        while node:
            if name == node.patient.name.lower():
                return node.patient
            node = node.left if name < node.patient.name.lower() else node.right
        return None

    def inorder(self):
        out = []

        def walk(n):
            if n:
                walk(n.left)
                out.append(n.patient)
                walk(n.right)

        walk(self.root)
        return out

    def delete(self, name):
        self.root = self._delete(self.root, name.lower())

    def _delete(self, node, name):
        if not node:
            return None
        if name < node.patient.name.lower():
            node.left = self._delete(node.left, name)
        elif name > node.patient.name.lower():
            node.right = self._delete(node.right, name)
        else:
            if not node.left:
                return node.right
            if not node.right:
                return node.left
            succ = node.right
            while succ.left:
                succ = succ.left
            node.patient = succ.patient
            node.right = self._delete(node.right, succ.patient.name.lower())
        return node


# ----------------------------------------------------------------- Queue
class Queue:
    """FIFO queue for regular OPD patients."""

    def __init__(self):
        self.items = []

    def enqueue(self, x):
        self.items.append(x)

    def dequeue(self):
        return self.items.pop(0) if self.items else None

    def is_empty(self):
        return not self.items

    def __len__(self):
        return len(self.items)


# -------------------------------------------------------- Priority Queue
class PriorityQueue:
    """Min-heap: lowest severity number is treated first.
    A counter keeps FIFO order between equal severities."""

    def __init__(self):
        self.heap = []
        self.counter = 0

    def push(self, patient):
        heapq.heappush(self.heap, (patient.severity, self.counter, patient))
        self.counter += 1

    def pop(self):
        return heapq.heappop(self.heap)[2] if self.heap else None

    def __len__(self):
        return len(self.heap)


# ----------------------------------------------------------------- Stack
class Stack:
    """Used for the undo feature."""

    def __init__(self):
        self.items = []

    def push(self, x):
        self.items.append(x)

    def pop(self):
        return self.items.pop() if self.items else None

    def is_empty(self):
        return not self.items


# ------------------------------------------------------------------ Tree
class TreeNode:
    def __init__(self, name):
        self.name = name
        self.children = []


class DepartmentTree:
    """General tree: Hospital -> Departments -> Units."""

    def __init__(self, root_name):
        self.root = TreeNode(root_name)

    def add(self, parent_name, child_name):
        parent = self._find(self.root, parent_name)
        if parent:
            parent.children.append(TreeNode(child_name))
            return True
        return False

    def _find(self, node, name):
        if node.name == name:
            return node
        for c in node.children:
            r = self._find(c, name)
            if r:
                return r
        return None

    def display(self, node=None, level=0):
        node = node or self.root
        print("   " * level + ("|-- " if level else "") + node.name)
        for c in node.children:
            self.display(c, level + 1)


# ----------------------------------------------------------------- Graph
class HospitalMap:
    """Weighted undirected graph (adjacency list); weights = metres."""

    def __init__(self):
        self.adj = {}

    def add_edge(self, a, b, w):
        self.adj.setdefault(a, []).append((b, w))
        self.adj.setdefault(b, []).append((a, w))

    def shortest_path(self, src, dst):
        """Dijkstra's algorithm."""
        if src not in self.adj or dst not in self.adj:
            return None, []
        dist = {n: float("inf") for n in self.adj}
        prev = {}
        dist[src] = 0
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue
            for v, w in self.adj[u]:
                if d + w < dist[v]:
                    dist[v] = d + w
                    prev[v] = u
                    heapq.heappush(pq, (dist[v], v))
        if dist[dst] == float("inf"):
            return None, []
        path, n = [dst], dst
        while n != src:
            n = prev[n]
            path.append(n)
        return dist[dst], path[::-1]


# ------------------------------------------------- Sorting and searching
def merge_sort(arr, key):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left, right = merge_sort(arr[:mid], key), merge_sort(arr[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]


def binary_search_age(sorted_patients, age):
    lo, hi, found = 0, len(sorted_patients) - 1, []
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_patients[mid].age == age:
            # collect neighbours with the same age
            l = mid
            while l >= 0 and sorted_patients[l].age == age:
                l -= 1
            r = mid
            while r < len(sorted_patients) and sorted_patients[r].age == age:
                r += 1
            return sorted_patients[l + 1:r]
        if sorted_patients[mid].age < age:
            lo = mid + 1
        else:
            hi = mid - 1
    return found


# ------------------------------------------------------ Main system class
class Hospital:
    def __init__(self):
        self.records = LinkedList()
        self.index = HashTable()
        self.name_tree = BST()
        self.opd_queue = Queue()
        self.emergency = PriorityQueue()
        self.undo_stack = Stack()
        self.next_id = 1001

        self.departments = DepartmentTree("City Hospital")
        for p, c in [("City Hospital", "Emergency"),
                     ("City Hospital", "OPD"),
                     ("City Hospital", "Surgery"),
                     ("Surgery", "Cardiac Surgery"),
                     ("Surgery", "Orthopedics"),
                     ("OPD", "General Medicine"),
                     ("OPD", "Pediatrics")]:
            self.departments.add(p, c)

        self.map = HospitalMap()
        for a, b, w in [("Entrance", "Reception", 30), ("Reception", "OPD", 50),
                        ("Reception", "Emergency", 80), ("Entrance", "Emergency", 120),
                        ("OPD", "Pharmacy", 40), ("Emergency", "Surgery", 60),
                        ("Pharmacy", "Lab", 35), ("OPD", "Lab", 90),
                        ("Surgery", "Lab", 70)]:
            self.map.add_edge(a, b, w)

    # --- patient operations
    def register(self, name, age, disease, severity=0):
        p = Patient(self.next_id, name, age, disease, severity)
        self.next_id += 1
        self.records.add(p)
        self.index.put(p.pid, p)
        self.name_tree.insert(p)
        (self.emergency.push if severity else self.opd_queue.enqueue)(p)
        self.undo_stack.push(("register", p))
        return p

    def treat_next(self):
        """Emergency patients always go before OPD patients."""
        p = self.emergency.pop() if len(self.emergency) else self.opd_queue.dequeue()
        return p

    def discharge(self, pid):
        p = self.index.get(pid)
        if not p:
            return None
        self._remove(p)
        self.undo_stack.push(("discharge", p))
        return p

    def _remove(self, p):
        self.records.remove(p.pid)
        self.index.delete(p.pid)
        self.name_tree.delete(p.name)
        self.opd_queue.items = [x for x in self.opd_queue.items if x.pid != p.pid]
        self.emergency.heap = [t for t in self.emergency.heap if t[2].pid != p.pid]
        heapq.heapify(self.emergency.heap)

    def _add_back(self, p):
        self.records.add(p)
        self.index.put(p.pid, p)
        self.name_tree.insert(p)
        (self.emergency.push if p.severity else self.opd_queue.enqueue)(p)

    def undo(self):
        if self.undo_stack.is_empty():
            return "Nothing to undo."
        action, p = self.undo_stack.pop()
        if action == "register":
            self._remove(p)
            return f"Undid registration of {p.name}."
        self._add_back(p)
        return f"Undid discharge of {p.name}."


# ------------------------------------------------------------------ Demo
def load_sample(h):
    for n, a, d, s in [("Ali Khan", 45, "Fever", 0), ("Sara Ahmed", 30, "Chest Pain", 1),
                       ("Bilal Raza", 22, "Fracture", 3), ("Hina Malik", 30, "Cough", 0),
                       ("Usman Tariq", 60, "Heart Attack", 1), ("Zara Sheikh", 8, "Flu", 0)]:
        h.register(n, a, d, s)


def show(title, items):
    print(f"\n--- {title} ---")
    for i in items:
        print("  ", i)
    if not items:
        print("   (none)")


def menu():
    h = Hospital()
    load_sample(h)
    print("Sample patients loaded.")
    while True:
        print("""
===== HOSPITAL MANAGEMENT SYSTEM =====
 1. Register patient          7. Sort patients (name/age)
 2. Treat next patient        8. Find patients by age (binary search)
 3. Find patient by ID (Hash) 9. Department structure (Tree)
 4. Find patient by name (BST) 10. Shortest route in hospital (Graph)
 5. Discharge patient         11. Undo last action (Stack)
 6. List all (Linked List)    0. Exit""")
        c = input("Choice: ").strip()
        try:
            if c == "1":
                name = input("Name: "); age = int(input("Age: "))
                dis = input("Disease: ")
                sev = int(input("Severity (0 normal, 1 critical .. 5 mild): "))
                print("Registered:", h.register(name, age, dis, sev))
            elif c == "2":
                p = h.treat_next()
                print("Treating:", p if p else "No patients waiting.")
            elif c == "3":
                print(h.index.get(int(input("Patient ID: "))) or "Not found.")
            elif c == "4":
                print(h.name_tree.search(input("Name: ")) or "Not found.")
            elif c == "5":
                p = h.discharge(int(input("Patient ID: ")))
                print("Discharged:" if p else "Not found.", p or "")
            elif c == "6":
                show("All patients", h.records.to_list())
            elif c == "7":
                k = input("Sort by (name/age): ").strip().lower()
                key = (lambda p: p.name.lower()) if k == "name" else (lambda p: p.age)
                show(f"Sorted by {k}", merge_sort(h.records.to_list(), key))
            elif c == "8":
                srt = merge_sort(h.records.to_list(), lambda p: p.age)
                show("Matches", binary_search_age(srt, int(input("Age: "))))
            elif c == "9":
                print(); h.departments.display()
            elif c == "10":
                print("Locations:", ", ".join(h.map.adj))
                d, path = h.map.shortest_path(input("From: ").strip(), input("To: ").strip())
                print(f"Distance {d} m: " + " -> ".join(path) if path else "No route.")
            elif c == "11":
                print(h.undo())
            elif c == "0":
                print("Goodbye!"); break
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter valid numbers.")


if __name__ == "__main__":
    menu()
