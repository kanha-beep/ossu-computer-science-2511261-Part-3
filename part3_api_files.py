from datetime import datetime
from pathlib import Path

import requests


BASE_URL = "https://dummyjson.com/products"
notes_path = Path(__file__).with_name("python_notes.txt")
error_log_path = Path(__file__).with_name("error_log.txt")


def log_error(function_name, error_type, message):
    # Store errors with timestamps so repeated runs build a history.
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] ERROR in {function_name}: {error_type} — {message}"
    with error_log_path.open("a", encoding="utf-8") as file:
        file.write(log_entry + "\n")


def safe_divide(a, b):
    # Return friendly error messages instead of letting the program crash.
    try:
        return a / b
    except ZeroDivisionError:
        return "Error: Cannot divide by zero"
    except TypeError:
        return "Error: Invalid input types"


def read_file_safe(filename):
    # The finally block runs for both success and failure cases.
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return file.read()
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return None
    finally:
        print("File operation attempt complete.")


def get_response(url, function_name):
    # Network failures are different from HTTP status-code failures.
    try:
        return requests.get(url, timeout=5)
    except requests.exceptions.ConnectionError:
        message = "Connection failed. Please check your internet."
        print(message)
        log_error(function_name, "ConnectionError", message)
    except requests.exceptions.Timeout:
        message = "Request timed out. Try again later."
        print(message)
        log_error(function_name, "Timeout", message)
    except Exception as error:
        message = str(error)
        print(f"Unexpected error: {message}")
        log_error(function_name, type(error).__name__, message)
    return None


def post_response(url, payload, function_name):
    # POST uses the same protective request pattern as GET.
    try:
        return requests.post(url, json=payload, timeout=5)
    except requests.exceptions.ConnectionError:
        message = "Connection failed. Please check your internet."
        print(message)
        log_error(function_name, "ConnectionError", message)
    except requests.exceptions.Timeout:
        message = "Request timed out. Try again later."
        print(message)
        log_error(function_name, "Timeout", message)
    except Exception as error:
        message = str(error)
        print(f"Unexpected error: {message}")
        log_error(function_name, type(error).__name__, message)
    return None


def fetch_json(url, function_name):
    # Only treat 200 as a successful fetch for this assignment flow.
    response = get_response(url, function_name)
    if response is None:
        return None

    if response.status_code != 200:
        message = f"HTTP {response.status_code}"
        print(f"Request failed for {url}: {message}")
        log_error(function_name, "HTTPError", message)
        return None

    return response.json()


def post_json(url, payload, function_name):
    # DummyJSON simulates create requests and returns JSON on success.
    response = post_response(url, payload, function_name)
    if response is None:
        return None

    if response.status_code not in (200, 201):
        message = f"HTTP {response.status_code}"
        print(f"POST failed for {url}: {message}")
        log_error(function_name, "HTTPError", message)
        return None

    return response.json()


def print_product_table(products, title):
    # Format the API data into a readable console table.
    print(title)
    print("ID  | Title                          | Category      | Price    | Rating")
    print("----|--------------------------------|---------------|----------|-------")
    for product in products:
        print(
            f"{product['id']:<3} | "
            f"{product['title'][:30]:<30} | "
            f"{product['category'][:13]:<13} | "
            f"${product['price']:<8.2f} | "
            f"{product['rating']:.2f}"
        )


initial_lines = [
    "Topic 1: Variables store data. Python is dynamically typed.",
    "Topic 2: Lists are ordered and mutable.",
    "Topic 3: Dictionaries store key-value pairs.",
    "Topic 4: Loops automate repetitive tasks.",
    "Topic 5: Exception handling prevents crashes.",
]

extra_lines = [
    "Topic 6: Functions help organize reusable code.",
    "Topic 7: File handling allows programs to store persistent data.",
]

with notes_path.open("w", encoding="utf-8") as file:
    for line in initial_lines:
        file.write(line + "\n")
print("File written successfully.")

with notes_path.open("a", encoding="utf-8") as file:
    for line in extra_lines:
        file.write(line + "\n")
print("Lines appended.")

with notes_path.open("r", encoding="utf-8") as file:
    lines = file.readlines()

for index, line in enumerate(lines, start=1):
    print(f"{index}. {line.rstrip()}")

print(f"Total number of lines in the file: {len(lines)}")

keyword = input("Enter a keyword to search in the notes: ").strip().lower()
matching_lines = [line.rstrip() for line in lines if keyword in line.lower()]

if matching_lines:
    print("Matching lines:")
    for line in matching_lines:
        print(line)
else:
    print(f"No lines found containing the keyword '{keyword}'.")

print()
print("Guarded Calculator Results:")
print(safe_divide(10, 2))
print(safe_divide(10, 0))
print(safe_divide("ten", 2))

print()
print("Guarded File Reader Results:")
notes_content = read_file_safe(notes_path)
if notes_content is not None:
    print(notes_content.rstrip())
read_file_safe("ghost_file.txt")

print()

products_response = fetch_json(f"{BASE_URL}?limit=20", "fetch_products")
products = products_response.get("products", []) if products_response else []

if products:
    print_product_table(products, "Fetched Products:")
    print()

    filtered_products = [product for product in products if product["rating"] >= 4.5]
    filtered_products.sort(key=lambda product: product["price"], reverse=True)
    print_product_table(
        filtered_products,
        "Filtered Products (rating >= 4.5, sorted by price desc):",
    )
else:
    print("No products available to display for Task 2 Step 1 and Step 2.")

print()

laptops_response = fetch_json(f"{BASE_URL}/category/laptops", "fetch_laptops")
laptops = laptops_response.get("products", []) if laptops_response else []

if laptops:
    print("Laptops Category Products:")
    for product in laptops:
        print(f"{product['title']}: ${product['price']:.2f}")
else:
    print("No laptop products available to display.")

print()

new_product = {
    "title": "My Custom Product",
    "price": 999,
    "category": "electronics",
    "description": "A product I created via API",
}

post_result = post_json(f"{BASE_URL}/add", new_product, "create_product")
if post_result:
    print("POST Response:")
    print(post_result)
else:
    print("Could not complete the simulated POST request.")

print()
while True:
    # Validate the input before calling the product lookup endpoint.
    product_input = input("Enter a product ID to look up (1–100), or 'quit' to exit: ").strip()

    if product_input.lower() == "quit":
        break

    if not product_input.isdigit():
        print("Warning: Please enter a whole number between 1 and 100.")
        continue

    product_id = int(product_input)
    if not 1 <= product_id <= 100:
        print("Warning: Product ID must be between 1 and 100.")
        continue

    response = get_response(f"{BASE_URL}/{product_id}", "lookup_product")
    if response is None:
        continue

    if response.status_code == 404:
        message = f"404 Not Found for product ID {product_id}"
        print("Product not found.")
        log_error("lookup_product", "HTTPError", message)
        continue

    if response.status_code == 200:
        product = response.json()
        print(f"Title: {product['title']}")
        print(f"Price: ${product['price']:.2f}")
    else:
        message = f"HTTP {response.status_code}"
        print(f"Unexpected HTTP status: {response.status_code}")
        log_error("lookup_product", "HTTPError", message)

print()
unreachable_url = "https://this-host-does-not-exist-xyz.com/api"
# This deliberate failure proves the connection logger works.
get_response(unreachable_url, "fetch_products")

missing_product_response = get_response(f"{BASE_URL}/999", "lookup_product")
if missing_product_response is not None and missing_product_response.status_code != 200:
    # A 404 is logged manually because the server was reached successfully.
    log_error("lookup_product", "HTTPError", "404 Not Found for product ID 999")
    print("Logged HTTP error for product ID 999.")

print()
print("Full error log contents:")
log_contents = read_file_safe(error_log_path)
if log_contents is not None:
    print(log_contents.rstrip())
