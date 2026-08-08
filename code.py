"""
GLOSSARY BILLING SYSTEM - Compact Version
A complete billing system with product, customer management, and invoice generation
"""

import json, os, uuid
from datetime import datetime
from typing import Dict, List, Optional

class Product:
    """Product class to store product details"""
    def __init__(self, product_id: str, name: str, price: float, category: str, quantity: int = 0):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.category = category
        self.quantity = quantity
    
    def to_dict(self) -> Dict:
        return {'product_id': self.product_id, 'name': self.name, 'price': self.price, 
                'category': self.category, 'quantity': self.quantity}
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Product':
        return cls(data['product_id'], data['name'], data['price'], data['category'], data.get('quantity', 0))
    
    def __str__(self) -> str:
        return f"{self.name} - ${self.price:.2f} ({self.quantity} in stock)"

class Customer:
    """Customer class to store customer information"""
    def __init__(self, customer_id: str, name: str, phone: str, email: str = '', address: str = ''):
        self.customer_id = customer_id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
    
    def to_dict(self) -> Dict:
        return {'customer_id': self.customer_id, 'name': self.name, 'phone': self.phone, 
                'email': self.email, 'address': self.address}
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Customer':
        return cls(data['customer_id'], data['name'], data['phone'], data.get('email', ''), data.get('address', ''))
    
    def __str__(self) -> str:
        return f"{self.name} - {self.phone}"

class InvoiceItem:
    """Item in an invoice"""
    def __init__(self, product_id: str, product_name: str, quantity: int, price: float):
        self.product_id = product_id
        self.product_name = product_name
        self.quantity = quantity
        self.price = price
        self.total = quantity * price
    
    def to_dict(self) -> Dict:
        return {'product_id': self.product_id, 'product_name': self.product_name, 
                'quantity': self.quantity, 'price': self.price, 'total': self.total}
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'InvoiceItem':
        item = cls(data['product_id'], data['product_name'], data['quantity'], data['price'])
        item.total = data['total']
        return item

class Invoice:
    """Invoice class to manage billing"""
    def __init__(self, invoice_id: str, customer_id: str, customer_name: str, items: List[InvoiceItem]):
        self.invoice_id = invoice_id
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.items = items
        self.date = datetime.now()
        self.subtotal = sum(item.total for item in items)
        self.tax = self.subtotal * 0.12
        self.discount = 0
        self.total = self.subtotal + self.tax - self.discount
    
    def apply_discount(self, percentage: float):
        self.discount = self.subtotal * (percentage / 100)
        self.total = self.subtotal + self.tax - self.discount
    
    def to_dict(self) -> Dict:
        return {'invoice_id': self.invoice_id, 'customer_id': self.customer_id, 
                'customer_name': self.customer_name, 'date': self.date.isoformat(),
                'items': [item.to_dict() for item in self.items], 'subtotal': self.subtotal,
                'tax': self.tax, 'discount': self.discount, 'total': self.total}
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Invoice':
        items = [InvoiceItem.from_dict(item) for item in data['items']]
        invoice = cls(data['invoice_id'], data['customer_id'], data['customer_name'], items)
        invoice.date = datetime.fromisoformat(data['date'])
        invoice.subtotal, invoice.tax, invoice.discount, invoice.total = data['subtotal'], data['tax'], data['discount'], data['total']
        return invoice
    
    def generate_invoice_text(self) -> str:
        lines = ["=" * 60, f"{'INVOICE':^60}", "=" * 60,
                 f"Invoice #: {self.invoice_id}", f"Date: {self.date.strftime('%Y-%m-%d %H:%M:%S')}",
                 f"Customer: {self.customer_name}", "-" * 60,
                 f"{'Item':<30} {'Qty':>5} {'Price':>10} {'Total':>10}", "-" * 60]
        for item in self.items:
            lines.append(f"{item.product_name[:30]:<30} {item.quantity:>5} ${item.price:>9.2f} ${item.total:>9.2f}")
        lines.extend(["-" * 60, f"{'Subtotal':>45} ${self.subtotal:>9.2f}",
                      f"{'Tax (12%)':>45} ${self.tax:>9.2f}"])
        if self.discount > 0:
            lines.append(f"{'Discount':>45} -${self.discount:>8.2f}")
        lines.extend([f"{'TOTAL':>45} ${self.total:>9.2f}", "=" * 60, "Thank you for your business!", "=" * 60])
        return "\n".join(lines)

class BillingSystem:
    """Main system to manage all operations"""
    def __init__(self, data_dir: str = 'data'):
        self.data_dir = data_dir
        self.products: Dict[str, Product] = {}
        self.customers: Dict[str, Customer] = {}
        self.invoices: Dict[str, Invoice] = {}
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        self.load_data()
    
    def load_data(self):
        for file_name, class_obj in [('products.json', Product), ('customers.json', Customer), ('invoices.json', Invoice)]:
            file_path = os.path.join(self.data_dir, file_name)
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    if file_name == 'products.json':
                        self.products = {pid: Product.from_dict(p) for pid, p in data.items()}
                    elif file_name == 'customers.json':
                        self.customers = {cid: Customer.from_dict(c) for cid, c in data.items()}
                    else:
                        self.invoices = {iid: Invoice.from_dict(inv) for iid, inv in data.items()}
    
    def save_data(self):
        for file_name, data_dict in [('products.json', self.products), ('customers.json', self.customers), ('invoices.json', self.invoices)]:
            file_path = os.path.join(self.data_dir, file_name)
            with open(file_path, 'w') as f:
                json.dump({k: v.to_dict() for k, v in data_dict.items()}, f, indent=2)
    
    def add_product(self, name: str, price: float, category: str, quantity: int = 0) -> Product:
        product_id = str(uuid.uuid4())[:8]
        product = Product(product_id, name, price, category, quantity)
        self.products[product_id] = product
        self.save_data()
        return product
    
    def update_product_stock(self, product_id: str, quantity: int) -> bool:
        if product_id in self.products:
            self.products[product_id].quantity = quantity
            self.save_data()
            return True
        return False
    
    def add_customer(self, name: str, phone: str, email: str = '', address: str = '') -> Customer:
        customer_id = str(uuid.uuid4())[:8]
        customer = Customer(customer_id, name, phone, email, address)
        self.customers[customer_id] = customer
        self.save_data()
        return customer
    
    def create_invoice(self, customer_id: str, items: List[tuple]) -> Optional[Invoice]:
        if customer_id not in self.customers:
            print("Customer not found!")
            return None
        customer = self.customers[customer_id]
        invoice_items = []
        for product_id, quantity in items:
            if product_id not in self.products:
                print(f"Product {product_id} not found!")
                return None
            product = self.products[product_id]
            if product.quantity < quantity:
                print(f"Insufficient stock for {product.name}")
                return None
            product.quantity -= quantity
            invoice_items.append(InvoiceItem(product_id, product.name, quantity, product.price))
        invoice_id = str(uuid.uuid4())[:8]
        invoice = Invoice(invoice_id, customer_id, customer.name, invoice_items)
        self.invoices[invoice_id] = invoice
        self.save_data()
        return invoice
    
    def generate_invoice(self, invoice_id: str) -> Optional[str]:
        if invoice_id not in self.invoices:
            return None
        return self.invoices[invoice_id].generate_invoice_text()
    
    def search_products(self, query: str) -> List[Product]:
        query = query.lower()
        return [p for p in self.products.values() if query in p.name.lower()]
    
    def get_products_by_category(self, category: str) -> List[Product]:
        return [p for p in self.products.values() if p.category.lower() == category.lower()]
    
    def get_sales_report(self) -> Dict:
        total_sales = total_invoices = 0
        top_products = {}
        for invoice in self.invoices.values():
            total_sales += invoice.total
            total_invoices += 1
            for item in invoice.items:
                if item.product_id not in top_products:
                    top_products[item.product_id] = {'name': item.product_name, 'quantity': 0, 'revenue': 0}
                top_products[item.product_id]['quantity'] += item.quantity
                top_products[item.product_id]['revenue'] += item.total
        top_products = sorted(top_products.values(), key=lambda x: x['revenue'], reverse=True)[:10]
        return {'total_sales': total_sales, 'total_invoices': total_invoices,
                'average_invoice': total_sales / total_invoices if total_invoices > 0 else 0,
                'top_products': top_products}

class Menu:
    """Menu interface for the billing system"""
    def __init__(self):
        self.system = BillingSystem()
    
    def clear_screen(self):
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display_header(self, title: str):
        self.clear_screen()
        print("=" * 60)
        print(f"{'GLOSSARY BILLING SYSTEM':^60}")
        print("=" * 60)
        print(f"{title:^60}")
        print("=" * 60)
    
    def display_products(self, products: List[Product]):
        if not products:
            print("No products found.")
            return
        print(f"{'ID':<10} {'Name':<25} {'Price':<10} {'Stock':<10} {'Category':<15}")
        print("-" * 70)
        for p in products:
            print(f"{p.product_id:<10} {p.name[:25]:<25} ${p.price:<9.2f} {p.quantity:<10} {p.category[:15]:<15}")
    
    def display_customers(self, customers: List[Customer]):
        if not customers:
            print("No customers found.")
            return
        print(f"{'ID':<10} {'Name':<25} {'Phone':<15} {'Email':<25}")
        print("-" * 75)
        for c in customers:
            print(f"{c.customer_id:<10} {c.name[:25]:<25} {c.phone:<15} {c.email[:25]:<25}")
    
    def main_menu(self):
        while True:
            self.display_header("MAIN MENU")
            print("\n1. Product Management\n2. Customer Management\n3. Create Invoice\n4. View Invoices\n5. Reports\n6. Exit")
            choice = input("\nSelect an option (1-6): ").strip()
            if choice == '1': self.product_menu()
            elif choice == '2': self.customer_menu()
            elif choice == '3': self.create_invoice_menu()
            elif choice == '4': self.view_invoices_menu()
            elif choice == '5': self.reports_menu()
            elif choice == '6':
                print("\nThank you for using Glossary Billing System!")
                break
            else:
                input("\nInvalid option. Press Enter to continue...")
    
    def product_menu(self):
        while True:
            self.display_header("PRODUCT MANAGEMENT")
            print("\n1. View All Products\n2. Add New Product\n3. Update Stock\n4. Search Products\n5. View by Category\n6. Back")
            choice = input("\nSelect an option (1-6): ").strip()
            if choice == '1':
                self.display_header("ALL PRODUCTS")
                self.display_products(list(self.system.products.values()))
                input("\nPress Enter to continue...")
            elif choice == '2':
                self.add_product_menu()
            elif choice == '3':
                self.update_stock_menu()
            elif choice == '4':
                query = input("Enter product name to search: ").strip()
                self.display_header("SEARCH RESULTS")
                self.display_products(self.system.search_products(query))
                input("\nPress Enter to continue...")
            elif choice == '5':
                category = input("Enter category: ").strip()
                self.display_header(f"PRODUCTS IN {category.upper()}")
                self.display_products(self.system.get_products_by_category(category))
                input("\nPress Enter to continue...")
            elif choice == '6':
                break
            else:
                input("\nInvalid option. Press Enter to continue...")
    
    def add_product_menu(self):
        self.display_header("ADD NEW PRODUCT")
        name = input("Product Name: ").strip()
        if not name:
            print("Product name is required!")
            input("\nPress Enter to continue...")
            return
        try:
            price = float(input("Price: $").strip())
            if price < 0:
                print("Price cannot be negative!")
                input("\nPress Enter to continue...")
                return
        except ValueError:
            print("Invalid price!")
            input("\nPress Enter to continue...")
            return
        category = input("Category: ").strip() or "General"
        try:
            quantity = int(input("Initial Stock Quantity: ").strip())
            quantity = max(0, quantity)
        except ValueError:
            quantity = 0
        product = self.system.add_product(name, price, category, quantity)
        print(f"\nProduct added successfully! ID: {product.product_id}")
        input("\nPress Enter to continue...")
    
    def update_stock_menu(self):
        self.display_header("UPDATE STOCK")
        product_id = input("Enter Product ID: ").strip()
        if product_id not in self.system.products:
            print("Product not found!")
            input("\nPress Enter to continue...")
            return
        product = self.system.products[product_id]
        print(f"\nCurrent stock for {product.name}: {product.quantity}")
        try:
            new_quantity = int(input("New quantity: ").strip())
            if new_quantity < 0:
                print("Quantity cannot be negative!")
                input("\nPress Enter to continue...")
                return
        except ValueError:
            print("Invalid quantity!")
            input("\nPress Enter to continue...")
            return
        self.system.update_product_stock(product_id, new_quantity)
        print("\nStock updated successfully!")
        input("\nPress Enter to continue...")
    
    def customer_menu(self):
        while True:
            self.display_header("CUSTOMER MANAGEMENT")
            print("\n1. View All Customers\n2. Add New Customer\n3. Back")
            choice = input("\nSelect an option (1-3): ").strip()
            if choice == '1':
                self.display_header("ALL CUSTOMERS")
                self.display_customers(list(self.system.customers.values()))
                input("\nPress Enter to continue...")
            elif choice == '2':
                self.add_customer_menu()
            elif choice == '3':
                break
            else:
                input("\nInvalid option. Press Enter to continue...")
    
    def add_customer_menu(self):
        self.display_header("ADD NEW CUSTOMER")
        name = input("Customer Name: ").strip()
        if not name:
            print("Customer name is required!")
            input("\nPress Enter to continue...")
            return
        phone = input("Phone Number: ").strip()
        if not phone:
            print("Phone number is required!")
            input("\nPress Enter to continue...")
            return
        email = input("Email (optional): ").strip()
        address = input("Address (optional): ").strip()
        customer = self.system.add_customer(name, phone, email, address)
        print(f"\nCustomer added successfully! ID: {customer.customer_id}")
        input("\nPress Enter to continue...")
    
    def create_invoice_menu(self):
        self.display_header("CREATE INVOICE")
        print("Available Customers:")
        self.display_customers(list(self.system.customers.values()))
        customer_id = input("\nEnter Customer ID: ").strip()
        if customer_id not in self.system.customers:
            print("Customer not found!")
            input("\nPress Enter to continue...")
            return
        print("\nAvailable Products:")
        self.display_products(list(self.system.products.values()))
        items = []
        while True:
            print("\nAdd item to invoice (or type 'done' to finish)")
            product_id = input("Product ID: ").strip()
            if product_id.lower() == 'done':
                break
            if product_id not in self.system.products:
                print("Product not found!")
                continue
            try:
                quantity = int(input("Quantity: ").strip())
                if quantity <= 0:
                    print("Quantity must be positive!")
                    continue
            except ValueError:
                print("Invalid quantity!")
                continue
            product = self.system.products[product_id]
            if product.quantity < quantity:
                print(f"Insufficient stock! Available: {product.quantity}")
                continue
            items.append((product_id, quantity))
            print(f"Added {quantity}x {product.name}")
        if not items:
            print("No items added to invoice!")
            input("\nPress Enter to continue...")
            return
        invoice = self.system.create_invoice(customer_id, items)
        if invoice:
            print("\n" + "=" * 60)
            print("INVOICE CREATED SUCCESSFULLY!")
            print("=" * 60)
            print(f"Invoice ID: {invoice.invoice_id}")
            print(f"Total: ${invoice.total:.2f}")
            if input("\nPrint invoice? (y/n): ").strip().lower() == 'y':
                print("\n" + self.system.generate_invoice(invoice.invoice_id))
            if input("\nApply discount? (y/n): ").strip().lower() == 'y':
                try:
                    discount_percent = float(input("Discount percentage: ").strip())
                    invoice.apply_discount(discount_percent)
                    self.system.save_data()
                    print(f"Discount applied! New total: ${invoice.total:.2f}")
                    print("\n" + self.system.generate_invoice(invoice.invoice_id))
                except ValueError:
                    print("Invalid discount percentage!")
        input("\nPress Enter to continue...")
    
    def view_invoices_menu(self):
        self.display_header("VIEW INVOICES")
        if not self.system.invoices:
            print("No invoices found.")
            input("\nPress Enter to continue...")
            return
        print(f"{'Invoice #':<12} {'Customer':<25} {'Date':<20} {'Total':<10}")
        print("-" * 70)
        for invoice in list(self.system.invoices.values())[-10:]:
            print(f"{invoice.invoice_id:<12} {invoice.customer_name[:25]:<25} {invoice.date.strftime('%Y-%m-%d'):<20} ${invoice.total:<9.2f}")
        invoice_id = input("\nEnter Invoice ID to view details (or press Enter to skip): ").strip()
        if invoice_id and invoice_id in self.system.invoices:
            print("\n" + self.system.generate_invoice(invoice_id))
        input("\nPress Enter to continue...")
    
    def reports_menu(self):
        self.display_header("REPORTS")
        report = self.system.get_sales_report()
        print("\nSALES SUMMARY")
        print("-" * 40)
        print(f"Total Sales: ${report['total_sales']:.2f}")
        print(f"Total Invoices: {report['total_invoices']}")
        print(f"Average Invoice: ${report['average_invoice']:.2f}")
        if report['top_products']:
            print("\nTOP SELLING PRODUCTS")
            print("-" * 40)
            print(f"{'Product':<30} {'Units Sold':<12} {'Revenue':<12}")
            for product in report['top_products']:
                print(f"{product['name'][:30]:<30} {product['quantity']:<12} ${product['revenue']:<11.2f}")
        input("\nPress Enter to continue...")

def main():
    try:
        Menu().main_menu()
    except KeyboardInterrupt:
        print("\n\nSystem terminated by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
