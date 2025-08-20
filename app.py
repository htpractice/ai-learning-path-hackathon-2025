from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import boto3
import json
# import psycopg2
# from psycopg2.extras import RealDictCursor
import os
from typing import List, Dict, Any
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)

# Initialize Bedrock client
bedrock_runtime = boto3.client(
    service_name='bedrock-runtime',
    region_name='us-west-2'
)

class LearningService:
    def __init__(self):
        # Database connections
        self.pg_conn = None
        self.vector_conn = None
        self.connect_databases()
    
    def connect_databases(self):
        """Connect to PostgreSQL and pgvector databases"""
        try:
            # For demo mode without database
            self.pg_conn = None
            self.vector_conn = None
            logger.info("Running in demo mode without database connections")
            # Uncomment below when database is set up:
            # # Main curriculum database
            # self.pg_conn = psycopg2.connect(
            #     host=os.getenv('POSTGRES_HOST', 'localhost'),
            #     database=os.getenv('POSTGRES_DB', 'curriculum_db'),
            #     user=os.getenv('POSTGRES_USER', 'postgres'),
            #     password=os.getenv('POSTGRES_PASSWORD', 'password'),
            #     port=os.getenv('POSTGRES_PORT', 5432)
            # )
            # 
            # # Vector database for context
            # self.vector_conn = psycopg2.connect(
            #     host=os.getenv('VECTOR_HOST', 'localhost'),
            #     database=os.getenv('VECTOR_DB', 'context_db'),
            #     user=os.getenv('VECTOR_USER', 'postgres'),
            #     password=os.getenv('VECTOR_PASSWORD', 'password'),
            #     port=os.getenv('VECTOR_PORT', 5432)
            # )
            # logger.info("Database connections established successfully")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
    
    def get_learning_paths(self) -> List[Dict]:
        """Fetch available learning paths from curriculum database"""
        if self.pg_conn is None:
            # Return sample data for demo mode
            return [
                {
                    'id': 1,
                    'title': 'Python Programming Basics',
                    'description': 'Learn the fundamentals of Python programming language',
                    'difficulty_level': 'Beginner',
                    'estimated_duration': '4 weeks'
                },
                {
                    'id': 2,
                    'title': 'Web Development with Flask',
                    'description': 'Build web applications using Flask framework',
                    'difficulty_level': 'Intermediate',
                    'estimated_duration': '6 weeks'
                },
                {
                    'id': 3,
                    'title': 'Machine Learning Fundamentals',
                    'description': 'Introduction to ML concepts and algorithms',
                    'difficulty_level': 'Advanced',
                    'estimated_duration': '8 weeks'
                }
            ]
        
        try:
            with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, title, description, difficulty_level, estimated_duration 
                    FROM learning_paths 
                    ORDER BY difficulty_level, title
                """)
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching learning paths: {e}")
            return []
    
    def get_learning_path_units(self, path_id: int) -> List[Dict]:
        """Get units for a specific learning path"""
        if self.pg_conn is None:
            # Return sample units for demo mode
            sample_units = {
                1: [  # Python Programming Basics - Complete Course
                    {
                        'id': 1,
                        'title': 'Introduction to Python Programming',
                        'content': '''<h4>Welcome to Python Programming!</h4>
                        <p>Python is a high-level, interpreted programming language created by Guido van Rossum and first released in 1991. It's designed to be readable and simple, making it an excellent choice for beginners.</p>
                        
                        <h5>Why Learn Python?</h5>
                        <ul>
                            <li><strong>Easy to Learn:</strong> Python has a simple syntax that closely resembles English</li>
                            <li><strong>Versatile:</strong> Used in web development, data science, AI, automation, and more</li>
                            <li><strong>Large Community:</strong> Extensive libraries and community support</li>
                            <li><strong>High Demand:</strong> One of the most popular programming languages in the job market</li>
                        </ul>
                        
                        <h5>Python Philosophy (The Zen of Python)</h5>
                        <blockquote>
                            <p><em>"Beautiful is better than ugly.<br>
                            Explicit is better than implicit.<br>
                            Simple is better than complex.<br>
                            Readability counts."</em></p>
                        </blockquote>
                        
                        <h5>Installing Python</h5>
                        <p>Download Python from <a href="https://python.org" target="_blank">python.org</a> or use package managers:</p>
                        <pre><code># macOS with Homebrew
brew install python

# Ubuntu/Debian
sudo apt install python3

# Windows
# Download from python.org</code></pre>
                        
                        <h5>Your First Python Program</h5>
                        <pre><code># hello.py
print("Hello, World!")
print("Welcome to Python programming!")</code></pre>
                        
                        <p>Run this program by saving it as <code>hello.py</code> and running <code>python hello.py</code> in your terminal.</p>''',
                        'order_index': 1,
                        'learning_objectives': 'Understand what Python is and its applications\nLearn Python philosophy and design principles\nInstall Python on your system\nWrite and run your first Python program\nUnderstand the Python interpreter'
                    },
                    {
                        'id': 2,
                        'title': 'Variables and Data Types',
                        'content': '''<h4>Python Variables and Data Types</h4>
                        <p>Variables are containers for storing data values. In Python, you don't need to declare variables before using them.</p>
                        
                        <h5>Creating Variables</h5>
                        <pre><code># Python variables are created when you assign a value
name = "Alice"
age = 25
height = 5.6
is_student = True</code></pre>
                        
                        <h5>Built-in Data Types</h5>
                        <table class="table table-striped">
                            <thead>
                                <tr><th>Type</th><th>Description</th><th>Example</th></tr>
                            </thead>
                            <tbody>
                                <tr><td><code>str</code></td><td>Text strings</td><td><code>"Hello World"</code></td></tr>
                                <tr><td><code>int</code></td><td>Whole numbers</td><td><code>42</code></td></tr>
                                <tr><td><code>float</code></td><td>Decimal numbers</td><td><code>3.14</code></td></tr>
                                <tr><td><code>bool</code></td><td>True/False values</td><td><code>True</code></td></tr>
                                <tr><td><code>list</code></td><td>Ordered collections</td><td><code>[1, 2, 3]</code></td></tr>
                                <tr><td><code>dict</code></td><td>Key-value pairs</td><td><code>{"key": "value"}</code></td></tr>
                            </tbody>
                        </table>
                        
                        <h5>Working with Strings</h5>
                        <pre><code># String operations
first_name = "John"
last_name = "Doe"
full_name = first_name + " " + last_name  # Concatenation
print(f"Hello, {full_name}!")  # f-strings (Python 3.6+)

# String methods
message = "python programming"
print(message.upper())        # PYTHON PROGRAMMING
print(message.title())        # Python Programming
print(message.replace("python", "Python"))  # Python programming</code></pre>
                        
                        <h5>Type Checking and Conversion</h5>
                        <pre><code># Check types
print(type(name))      # <class 'str'>
print(type(age))       # <class 'int'>
print(type(height))    # <class 'float'>

# Type conversion
age_str = str(age)     # Convert int to string
price = float("19.99") # Convert string to float
count = int("5")       # Convert string to int</code></pre>
                        
                        <h5>Variable Naming Rules</h5>
                        <ul>
                            <li>Must start with a letter (a-z, A-Z) or underscore (_)</li>
                            <li>Can contain letters, numbers, and underscores</li>
                            <li>Case-sensitive (<code>age</code> and <code>Age</code> are different)</li>
                            <li>Cannot use Python keywords (<code>if</code>, <code>for</code>, <code>while</code>, etc.)</li>
                            <li>Use descriptive names: <code>student_count</code> instead of <code>sc</code></li>
                        </ul>''',
                        'order_index': 2,
                        'learning_objectives': 'Create and use variables in Python\nUnderstand different data types (str, int, float, bool)\nPerform type checking and conversion\nWork with strings and string methods\nFollow Python naming conventions'
                    },
                    {
                        'id': 3,
                        'title': 'Control Flow - Conditionals',
                        'content': '''<h4>Conditional Statements in Python</h4>
                        <p>Conditional statements allow your program to make decisions and execute different code based on conditions.</p>
                        
                        <h5>Basic if Statement</h5>
                        <pre><code>age = 18
if age >= 18:
    print("You are eligible to vote!")
    print("Welcome to democracy!")</code></pre>
                        
                        <h5>if-else Statement</h5>
                        <pre><code>temperature = 25
if temperature > 30:
    print("It's hot outside!")
else:
    print("Nice weather today!")</code></pre>
                        
                        <h5>if-elif-else Chain</h5>
                        <pre><code>grade = 85

if grade >= 90:
    letter_grade = "A"
    print("Excellent work!")
elif grade >= 80:
    letter_grade = "B"
    print("Good job!")
elif grade >= 70:
    letter_grade = "C"
    print("Satisfactory")
elif grade >= 60:
    letter_grade = "D"
    print("Needs improvement")
else:
    letter_grade = "F"
    print("Please see instructor")

print(f"Your grade: {letter_grade}")</code></pre>
                        
                        <h5>Comparison Operators</h5>
                        <table class="table table-striped">
                            <thead>
                                <tr><th>Operator</th><th>Description</th><th>Example</th></tr>
                            </thead>
                            <tbody>
                                <tr><td><code>==</code></td><td>Equal to</td><td><code>5 == 5</code> → True</td></tr>
                                <tr><td><code>!=</code></td><td>Not equal to</td><td><code>5 != 3</code> → True</td></tr>
                                <tr><td><code>&gt;</code></td><td>Greater than</td><td><code>5 &gt; 3</code> → True</td></tr>
                                <tr><td><code>&lt;</code></td><td>Less than</td><td><code>3 &lt; 5</code> → True</td></tr>
                                <tr><td><code>&gt;=</code></td><td>Greater than or equal</td><td><code>5 &gt;= 5</code> → True</td></tr>
                                <tr><td><code>&lt;=</code></td><td>Less than or equal</td><td><code>3 &lt;= 5</code> → True</td></tr>
                            </tbody>
                        </table>
                        
                        <h5>Logical Operators</h5>
                        <pre><code># and operator - both conditions must be True
age = 25
has_license = True
if age >= 18 and has_license:
    print("You can drive!")

# or operator - at least one condition must be True
day = "Saturday"
if day == "Saturday" or day == "Sunday":
    print("It's weekend!")

# not operator - reverses the boolean value
is_raining = False
if not is_raining:
    print("Let's go for a walk!")</code></pre>
                        
                        <h5>Practical Example: User Authentication</h5>
                        <pre><code>username = input("Enter username: ")
password = input("Enter password: ")

if username == "admin" and password == "secret123":
    print("Welcome, Administrator!")
    print("Access granted to admin panel")
elif username == "user" and password == "pass123":
    print("Welcome, User!")
    print("Access granted to user dashboard")
else:
    print("Invalid credentials!")
    print("Access denied")</code></pre>''',
                        'order_index': 3,
                        'learning_objectives': 'Write conditional statements using if, elif, and else\nUse comparison operators to compare values\nCombine conditions with logical operators (and, or, not)\nBuild decision-making logic in programs\nHandle multiple conditions efficiently'
                    },
                    {
                        'id': 4,
                        'title': 'Loops and Iteration',
                        'content': '''<h4>Loops in Python</h4>
                        <p>Loops allow you to repeat code multiple times efficiently, which is essential for automation and processing collections of data.</p>
                        
                        <h5>For Loops - Iterating Over Sequences</h5>
                        <pre><code># Loop through a list
fruits = ["apple", "banana", "orange", "grape"]
for fruit in fruits:
    print(f"I like {fruit}")

# Loop through a string
word = "Python"
for letter in word:
    print(letter)

# Using range() for numbers
for i in range(5):  # 0, 1, 2, 3, 4
    print(f"Count: {i}")

# Range with start, stop, step
for i in range(2, 10, 2):  # 2, 4, 6, 8
    print(i)</code></pre>
                        
                        <h5>While Loops - Repeat Until Condition is False</h5>
                        <pre><code># Basic while loop
count = 0
while count < 5:
    print(f"Count is {count}")
    count += 1  # Same as count = count + 1

# User input loop
user_input = ""
while user_input.lower() != "quit":
    user_input = input("Enter command (or 'quit' to exit): ")
    if user_input.lower() != "quit":
        print(f"You entered: {user_input}")
print("Goodbye!")</code></pre>
                        
                        <h5>Loop Control Statements</h5>
                        <pre><code># break - exit the loop immediately
for i in range(10):
    if i == 5:
        break  # Exit when i equals 5
    print(i)  # Prints: 0, 1, 2, 3, 4

# continue - skip the rest of current iteration
for i in range(10):
    if i % 2 == 0:  # Skip even numbers
        continue
    print(i)  # Prints: 1, 3, 5, 7, 9</code></pre>
                        
                        <h5>Nested Loops</h5>
                        <pre><code># Multiplication table
for i in range(1, 4):  # 1, 2, 3
    for j in range(1, 4):  # 1, 2, 3
        result = i * j
        print(f"{i} x {j} = {result}")
    print("---")  # Separator between tables</code></pre>
                        
                        <h5>Practical Examples</h5>
                        <pre><code># Example 1: Finding prime numbers
def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True

print("Prime numbers between 1 and 20:")
for num in range(1, 21):
    if is_prime(num):
        print(num, end=" ")

# Example 2: Processing a shopping list
shopping_list = ["milk", "bread", "eggs", "butter", "cheese"]
total_items = len(shopping_list)

print(f"Shopping List ({total_items} items):")
for index, item in enumerate(shopping_list, 1):
    print(f"{index}. {item.title()}")

# Example 3: Password validation
attempts = 3
while attempts > 0:
    password = input("Enter password: ")
    if password == "secure123":
        print("Access granted!")
        break
    else:
        attempts -= 1
        if attempts > 0:
            print(f"Wrong password. {attempts} attempts remaining.")
        else:
            print("Access denied! Too many failed attempts.")
</code></pre>''',
                        'order_index': 4,
                        'learning_objectives': 'Use for loops to iterate over sequences\nImplement while loops for conditional repetition\nControl loop execution with break and continue\nWrite nested loops for complex iterations\nApply loops to solve real-world problems'
                    },
                    {
                        'id': 5,
                        'title': 'Functions and Modularity',
                        'content': '''<h4>Functions in Python</h4>
                        <p>Functions are reusable blocks of code that perform specific tasks. They help organize your code, avoid repetition, and make programs easier to understand and maintain.</p>
                        
                        <h5>Defining Functions</h5>
                        <pre><code># Basic function definition
def greet():
    print("Hello, World!")
    print("Welcome to Python!")

# Call the function
greet()  # Output: Hello, World!
         #         Welcome to Python!</code></pre>
                        
                        <h5>Functions with Parameters</h5>
                        <pre><code># Function with parameters
def greet_person(name, age):
    print(f"Hello, {name}!")
    print(f"You are {age} years old.")

# Call with arguments
greet_person("Alice", 25)
greet_person("Bob", 30)

# Default parameters
def introduce(name, country="Unknown"):
    print(f"Hi, I'm {name} from {country}")

introduce("John")  # Uses default: Unknown
introduce("Marie", "France")  # Uses provided: France</code></pre>
                        
                        <h5>Return Values</h5>
                        <pre><code># Function that returns a value
def add_numbers(a, b):
    result = a + b
    return result

# Function that returns multiple values
def calculate_stats(numbers):
    total = sum(numbers)
    average = total / len(numbers)
    maximum = max(numbers)
    minimum = min(numbers)
    return total, average, maximum, minimum

# Using return values
sum_result = add_numbers(5, 3)
print(f"5 + 3 = {sum_result}")

# Unpacking multiple return values
numbers = [10, 20, 30, 40, 50]
total, avg, max_val, min_val = calculate_stats(numbers)
print(f"Total: {total}, Average: {avg}, Max: {max_val}, Min: {min_val}")</code></pre>
                        
                        <h5>Variable Arguments</h5>
                        <pre><code># *args for variable number of arguments
def sum_all(*numbers):
    total = 0
    for num in numbers:
        total += num
    return total

print(sum_all(1, 2, 3))        # 6
print(sum_all(1, 2, 3, 4, 5))  # 15

# **kwargs for keyword arguments
def create_profile(**info):
    print("User Profile:")
    for key, value in info.items():
        print(f"  {key.title()}: {value}")

create_profile(name="John", age=30, city="New York", job="Developer")</code></pre>
                        
                        <h5>Lambda Functions (Anonymous Functions)</h5>
                        <pre><code># Lambda function syntax: lambda arguments: expression
square = lambda x: x ** 2
print(square(5))  # 25

# Using lambda with built-in functions
numbers = [1, 2, 3, 4, 5]
squared = list(map(lambda x: x ** 2, numbers))
print(squared)  # [1, 4, 9, 16, 25]

# Filtering with lambda
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(even_numbers)  # [2, 4]</code></pre>
                        
                        <h5>Practical Example: Temperature Converter</h5>
                        <pre><code>def celsius_to_fahrenheit(celsius):
    """Convert Celsius to Fahrenheit"""
    fahrenheit = (celsius * 9/5) + 32
    return fahrenheit

def fahrenheit_to_celsius(fahrenheit):
    """Convert Fahrenheit to Celsius"""
    celsius = (fahrenheit - 32) * 5/9
    return celsius

def temperature_converter():
    """Interactive temperature converter"""
    print("Temperature Converter")
    print("1. Celsius to Fahrenheit")
    print("2. Fahrenheit to Celsius")
    
    choice = input("Choose conversion (1 or 2): ")
    temp = float(input("Enter temperature: "))
    
    if choice == "1":
        result = celsius_to_fahrenheit(temp)
        print(f"{temp}°C = {result:.2f}°F")
    elif choice == "2":
        result = fahrenheit_to_celsius(temp)
        print(f"{temp}°F = {result:.2f}°C")
    else:
        print("Invalid choice!")

# Run the converter
temperature_converter()</code></pre>
                        
                        <h5>Best Practices</h5>
                        <ul>
                            <li><strong>Use descriptive names:</strong> <code>calculate_area()</code> instead of <code>calc()</code></li>
                            <li><strong>Keep functions small:</strong> Each function should do one thing well</li>
                            <li><strong>Add docstrings:</strong> Document what your function does</li>
                            <li><strong>Use type hints:</strong> <code>def add(a: int, b: int) -> int:</code></li>
                            <li><strong>Avoid side effects:</strong> Functions should be predictable</li>
                        </ul>''',
                        'order_index': 5,
                        'learning_objectives': 'Define and call functions with parameters\nUse return statements to get values from functions\nWork with default parameters and variable arguments\nUnderstand scope and variable lifetime\nWrite reusable and modular code\nApply best practices for function design'
                    }
                ],
                2: [  # Web Development
                    {
                        'id': 4,
                        'title': 'Introduction to Web Development',
                        'content': '<h4>Web Development Basics</h4><p>Learn the fundamentals of building web applications.</p>',
                        'order_index': 1,
                        'learning_objectives': 'Understand web development\nLearn about Flask\nCreate first web app'
                    }
                ],
                3: [  # Machine Learning
                    {
                        'id': 5,
                        'title': 'ML Introduction',
                        'content': '<h4>Machine Learning Overview</h4><p>Introduction to machine learning concepts and applications.</p>',
                        'order_index': 1,
                        'learning_objectives': 'Understand ML concepts\nLearn about algorithms\nExplore applications'
                    }
                ]
            }
            return sample_units.get(path_id, [])
        
        try:
            with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT u.id, u.title, u.content, u.order_index, u.learning_objectives
                    FROM units u
                    WHERE u.learning_path_id = %s
                    ORDER BY u.order_index
                """, (path_id,))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching units: {e}")
            return []
    
    def get_unit_mcqs(self, unit_id: int) -> List[Dict]:
        """Get MCQs for a specific unit"""
        if self.pg_conn is None:
            # Return sample MCQs for demo mode
            sample_mcqs = {
                1: [  # Introduction to Python Programming
                    {
                        'id': 1,
                        'question': 'Who created the Python programming language?',
                        'options': ['Bill Gates', 'Guido van Rossum', 'Linus Torvalds', 'James Gosling'],
                        'correct_answer': 1,
                        'explanation': 'Guido van Rossum created Python and first released it in 1991. He is often referred to as Python\'s "Benevolent Dictator For Life" (BDFL).'
                    },
                    {
                        'id': 2,
                        'question': 'Which of the following best describes Python\'s philosophy?',
                        'options': ['Complex is better than simple', 'Readability counts', 'Implicit is better than explicit', 'Ugly is better than beautiful'],
                        'correct_answer': 1,
                        'explanation': 'From the Zen of Python: "Readability counts" and "Simple is better than complex" are core principles of Python\'s design philosophy.'
                    }
                ],
                2: [  # Variables and Data Types
                    {
                        'id': 3,
                        'question': 'What will be the output of: print(type(3.14))?',
                        'options': ['<class \'int\'>', '<class \'float\'>', '<class \'str\'>', '<class \'decimal\'>'],
                        'correct_answer': 1,
                        'explanation': '3.14 is a floating-point number, so type(3.14) returns <class \'float\'>.'
                    },
                    {
                        'id': 4,
                        'question': 'Which variable name follows Python naming conventions?',
                        'options': ['2nd_variable', 'student-name', 'student_name', 'class'],
                        'correct_answer': 2,
                        'explanation': 'student_name follows Python conventions: starts with letter, uses underscore for separation, and doesn\'t use reserved keywords.'
                    },
                    {
                        'id': 5,
                        'question': 'What does the f-string f"Hello, {name}!" do?',
                        'options': ['Creates a function', 'Formats a string with variables', 'Defines a float', 'Imports a module'],
                        'correct_answer': 1,
                        'explanation': 'f-strings (formatted string literals) allow you to embed expressions inside string literals using curly braces {}.'
                    }
                ],
                3: [  # Control Flow - Conditionals
                    {
                        'id': 6,
                        'question': 'What will this code print?\nage = 16\nif age >= 18:\n    print("Adult")\nelse:\n    print("Minor")',
                        'options': ['Adult', 'Minor', 'Error', 'Nothing'],
                        'correct_answer': 1,
                        'explanation': 'Since age (16) is less than 18, the condition is False, so the else block executes and prints "Minor".'
                    },
                    {
                        'id': 7,
                        'question': 'Which logical operator returns True only when both conditions are True?',
                        'options': ['or', 'and', 'not', 'if'],
                        'correct_answer': 1,
                        'explanation': 'The "and" operator returns True only when both conditions are True. If either condition is False, it returns False.'
                    },
                    {
                        'id': 8,
                        'question': 'In an if-elif-else statement, what happens when multiple conditions are True?',
                        'options': ['All matching blocks execute', 'Only the first True condition executes', 'Only the last True condition executes', 'An error occurs'],
                        'correct_answer': 1,
                        'explanation': 'In if-elif-else chains, only the first True condition executes. Once a condition is met, the rest are skipped.'
                    }
                ],
                4: [  # Loops and Iteration
                    {
                        'id': 9,
                        'question': 'What does range(5) generate?',
                        'options': ['[1, 2, 3, 4, 5]', '[0, 1, 2, 3, 4]', '[0, 1, 2, 3, 4, 5]', '[1, 2, 3, 4]'],
                        'correct_answer': 1,
                        'explanation': 'range(5) generates numbers from 0 to 4 (5 is exclusive). It starts at 0 by default and generates 5 numbers.'
                    },
                    {
                        'id': 10,
                        'question': 'What does the "break" statement do in a loop?',
                        'options': ['Skips the current iteration', 'Exits the loop completely', 'Restarts the loop', 'Pauses the loop temporarily'],
                        'correct_answer': 1,
                        'explanation': 'The "break" statement immediately exits the current loop, regardless of the loop condition.'
                    },
                    {
                        'id': 11,
                        'question': 'What\'s the difference between "continue" and "break"?',
                        'options': ['No difference', 'continue exits, break skips', 'continue skips iteration, break exits loop', 'Both exit the loop'],
                        'correct_answer': 2,
                        'explanation': 'continue skips the rest of the current iteration and moves to the next, while break exits the entire loop.'
                    }
                ],
                5: [  # Functions and Modularity
                    {
                        'id': 12,
                        'question': 'What keyword is used to define a function in Python?',
                        'options': ['function', 'def', 'func', 'define'],
                        'correct_answer': 1,
                        'explanation': 'The "def" keyword is used to define functions in Python, followed by the function name and parameters.'
                    },
                    {
                        'id': 13,
                        'question': 'What will this function return?\ndef add(a, b=5):\n    return a + b\nresult = add(3)',
                        'options': ['3', '5', '8', 'Error'],
                        'correct_answer': 2,
                        'explanation': 'The function has a default parameter b=5. When called with add(3), a=3 and b=5 (default), so it returns 3+5=8.'
                    },
                    {
                        'id': 14,
                        'question': 'What does *args allow in a function definition?',
                        'options': ['Required arguments', 'Variable number of arguments', 'Keyword arguments', 'Default arguments'],
                        'correct_answer': 1,
                        'explanation': '*args allows a function to accept a variable number of positional arguments, collected into a tuple.'
                    }
                ]
            }
            return sample_mcqs.get(unit_id, [])
        
        try:
            with self.pg_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT id, question, options, correct_answer, explanation
                    FROM mcqs
                    WHERE unit_id = %s
                    ORDER BY id
                """, (unit_id,))
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error fetching MCQs: {e}")
            return []
    
    def get_relevant_context(self, query: str, limit: int = 3) -> List[str]:
        """Retrieve relevant context from pgvector"""
        if self.vector_conn is None:
            # Return sample context for demo mode
            sample_context = [
                "Python is a high-level programming language known for its simplicity and readability.",
                "Variables in programming are containers that store data values for later use.",
                "Control structures like loops and conditionals control the flow of program execution."
            ]
            return sample_context[:limit]
        
        try:
            with self.vector_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT content, metadata
                    FROM wiki_embeddings
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s
                """, (query, limit))
                results = cursor.fetchall()
                return [result['content'] for result in results]
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return []
    
    def generate_bedrock_response(self, prompt: str, context: List[str] = None) -> str:
        """Generate response using Bedrock LLM"""
        try:
            # Prepare context-enhanced prompt
            if context:
                context_text = "\n\n".join(context)
                enhanced_prompt = f"""
Context from documentation:
{context_text}

User Query: {prompt}

Please provide a helpful response based on the context above.
"""
            else:
                enhanced_prompt = prompt
            
            body = {
                "messages": [
                    {
                        "role": "user",
                        "content": enhanced_prompt
                    }
                ],
                "max_tokens": 500,
                "temperature": 0.7
            }
            
            response = bedrock_runtime.invoke_model(
                modelId='openai.gpt-oss-120b-1:0',
                body=json.dumps(body),
                contentType='application/json',
                accept='application/json'
            )
            
            response_body = json.loads(response['body'].read())
            return response_body['choices'][0]['message']['content']
        
        except Exception as e:
            logger.error(f"Bedrock API error: {e}")
            return "I apologize, but I'm having trouble generating a response right now."

# Initialize service
learning_service = LearningService()

@app.route('/')
def home():
    """Serve the main learning interface"""
    return render_template('index.html')

@app.route('/api/learning-paths', methods=['GET'])
def get_learning_paths():
    """API endpoint to get all learning paths"""
    paths = learning_service.get_learning_paths()
    return jsonify({
        'success': True,
        'data': paths
    })

@app.route('/api/learning-paths/<int:path_id>/units', methods=['GET'])
def get_path_units(path_id):
    """Get units for a specific learning path"""
    units = learning_service.get_learning_path_units(path_id)
    return jsonify({
        'success': True,
        'data': units
    })

@app.route('/api/units/<int:unit_id>/mcqs', methods=['GET'])
def get_unit_mcqs(unit_id):
    """Get MCQs for a specific unit"""
    mcqs = learning_service.get_unit_mcqs(unit_id)
    return jsonify({
        'success': True,
        'data': mcqs
    })

@app.route('/api/ask-learning-path', methods=['POST'])
def ask_learning_path():
    """Generate learning path recommendation using Bedrock"""
    data = request.get_json()
    user_query = data.get('query', '')
    
    if not user_query:
        return jsonify({
            'success': False,
            'error': 'Query is required'
        }), 400
    
    # Get relevant context
    context = learning_service.get_relevant_context(user_query)
    
    # Generate learning path recommendation
    prompt = f"""
Based on the user's request: "{user_query}"

Please recommend a structured learning path with the following format:
1. Suggested learning path title
2. Brief description
3. List of 3-5 main units/topics to cover
4. Estimated difficulty level (Beginner/Intermediate/Advanced)
5. Estimated duration

Make the recommendation specific and actionable.
"""
    
    response = learning_service.generate_bedrock_response(prompt, context)
    
    return jsonify({
        'success': True,
        'recommendation': response,
        'context_used': len(context) > 0
    })

@app.route('/api/mcq/feedback', methods=['POST'])
def get_mcq_feedback():
    """Provide feedback for MCQ answers using Bedrock"""
    data = request.get_json()
    question = data.get('question', '')
    user_answer = data.get('user_answer', '')
    correct_answer = data.get('correct_answer', '')
    explanation = data.get('explanation', '')
    
    if user_answer == correct_answer:
        return jsonify({
            'success': True,
            'is_correct': True,
            'feedback': "Correct! " + explanation
        })
    
    # Get context for wrong answer explanation
    context = learning_service.get_relevant_context(question)
    
    prompt = f"""
The user answered a question incorrectly. Please provide helpful feedback.

Question: {question}
User's Answer: {user_answer}
Correct Answer: {correct_answer}
Basic Explanation: {explanation}

Please provide:
1. Why the user's answer was incorrect
2. A clear explanation of the correct concept
3. Suggestions for what the user should study next
4. Any helpful tips to remember this concept

Be encouraging and educational in your response.
"""
    
    feedback = learning_service.generate_bedrock_response(prompt, context)
    
    return jsonify({
        'success': True,
        'is_correct': False,
        'feedback': feedback
    })

@app.route('/api/unit/completion', methods=['POST'])
def mark_unit_complete():
    """Mark a unit as completed for user progress tracking"""
    data = request.get_json()
    user_id = data.get('user_id', 'anonymous')
    unit_id = data.get('unit_id')
    score = data.get('score', 0)
    
    if learning_service.pg_conn is None:
        # Demo mode - just return success
        logger.info(f"Demo mode: Unit {unit_id} completed by {user_id} with score {score}")
        return jsonify({
            'success': True,
            'message': 'Unit marked as completed (demo mode)'
        })
    
    try:
        with learning_service.pg_conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO user_progress (user_id, unit_id, completed_at, score)
                VALUES (%s, %s, NOW(), %s)
                ON CONFLICT (user_id, unit_id) 
                DO UPDATE SET completed_at = NOW(), score = %s
            """, (user_id, unit_id, score, score))
            learning_service.pg_conn.commit()
        
        return jsonify({
            'success': True,
            'message': 'Unit marked as completed'
        })
    except Exception as e:
        logger.error(f"Error marking unit complete: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to update progress'
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat_with_ai():
    """Chat with AI assistant about learning content"""
    data = request.get_json()
    user_message = data.get('message', '')
    context = data.get('context', {})
    
    if not user_message:
        return jsonify({
            'success': False,
            'error': 'Message is required'
        }), 400
    
    try:
        # Get relevant context from knowledge base
        relevant_context = learning_service.get_relevant_context(user_message, limit=3)
        
        # Build context-aware prompt
        prompt = build_chat_prompt(user_message, context, relevant_context)
        
        # Generate response using Bedrock
        response = learning_service.generate_bedrock_response(prompt, relevant_context)
        
        # Generate quick actions based on context and response
        quick_actions = generate_quick_actions(user_message, context, response)
        
        return jsonify({
            'success': True,
            'response': response,
            'quickActions': quick_actions,
            'context_used': len(relevant_context) > 0
        })
        
    except Exception as e:
        logger.error(f"Chat API error: {e}")
        return jsonify({
            'success': False,
            'error': 'Failed to generate response'
        }), 500

def build_chat_prompt(user_message, context, relevant_context):
    """Build a comprehensive prompt for the chat AI"""
    
    # Build context string
    context_info = []
    if context.get('currentPath'):
        context_info.append(f"Current learning path: {context['currentPath']}")
    if context.get('currentUnit'):
        context_info.append(f"Current unit: {context['currentUnit']}")
    if context.get('progress'):
        context_info.append(f"Learning progress: {context['progress']:.1f}%")
    
    context_string = "\n".join(context_info) if context_info else "No active learning session"
    
    # Build knowledge base context
    knowledge_context = "\n".join(relevant_context) if relevant_context else ""
    
    prompt = f"""You are an AI learning assistant helping students with their educational journey. 

LEARNING CONTEXT:
{context_string}

KNOWLEDGE BASE:
{knowledge_context}

USER QUESTION: {user_message}

Please provide a helpful, educational response that:
1. Directly addresses the user's question
2. Uses the learning context to provide personalized guidance
3. Incorporates relevant information from the knowledge base
4. Encourages continued learning and engagement
5. Is concise but comprehensive
6. Uses a friendly, supportive tone

If the question relates to the current learning material, provide specific explanations and examples.
If the user seems confused, offer clarification and suggest next steps.
If they're doing well, provide encouragement and additional insights.

Response:"""
    
    return prompt

def generate_quick_actions(user_message, context, response):
    """Generate contextual quick action buttons"""
    actions = []
    
    # Analyze message intent and context to suggest actions
    message_lower = user_message.lower()
    
    if any(word in message_lower for word in ['explain', 'what is', 'how does', 'why']):
        if context.get('currentUnit'):
            actions.append({
                'type': 'example',
                'text': 'Give me an example',
                'topic': context.get('currentUnit')
            })
    
    if any(word in message_lower for word in ['difficult', 'hard', 'confused', 'don\'t understand']):
        actions.extend([
            {
                'type': 'explain',
                'text': 'Explain in simpler terms',
                'topic': context.get('currentUnit', 'this topic')
            },
            {
                'type': 'example',
                'text': 'Show me an example',
                'topic': context.get('currentUnit', 'this concept')
            }
        ])
    
    if context.get('currentUnit') and context.get('progress', 0) < 100:
        actions.append({
            'type': 'next',
            'text': 'Continue to next unit',
            'topic': 'next'
        })
    
    # Add common helpful actions
    if len(actions) < 3:
        actions.extend([
            {
                'type': 'question',
                'text': 'Ask another question',
                'topic': 'general'
            },
            {
                'type': 'tips',
                'text': 'Give me study tips',
                'topic': 'learning'
            }
        ])
    
    return actions[:3]  # Limit to 3 actions

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
