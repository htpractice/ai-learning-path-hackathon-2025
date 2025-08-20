-- AI Learning Management System Database Setup
-- This script sets up the database schema for the learning management system

-- Create main curriculum database
-- Note: You may need to create the database first using: CREATE DATABASE curriculum_db;

-- Learning paths table
CREATE TABLE IF NOT EXISTS learning_paths (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    difficulty_level VARCHAR(50) DEFAULT 'Beginner',
    estimated_duration VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Units table
CREATE TABLE IF NOT EXISTS units (
    id SERIAL PRIMARY KEY,
    learning_path_id INTEGER REFERENCES learning_paths(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    content TEXT,
    learning_objectives TEXT,
    order_index INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- MCQs table
CREATE TABLE IF NOT EXISTS mcqs (
    id SERIAL PRIMARY KEY,
    unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
    question TEXT NOT NULL,
    options JSON NOT NULL,
    correct_answer INTEGER NOT NULL,
    explanation TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- User progress tracking
CREATE TABLE IF NOT EXISTS user_progress (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    unit_id INTEGER REFERENCES units(id) ON DELETE CASCADE,
    completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    score INTEGER DEFAULT 0,
    attempts INTEGER DEFAULT 1,
    time_spent INTEGER DEFAULT 0, -- in minutes
    UNIQUE(user_id, unit_id)
);

-- User sessions for tracking learning paths
CREATE TABLE IF NOT EXISTS user_sessions (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    learning_path_id INTEGER REFERENCES learning_paths(id) ON DELETE CASCADE,
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    current_unit_id INTEGER REFERENCES units(id),
    total_score INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'in_progress' -- 'in_progress', 'completed', 'paused'
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_units_learning_path ON units(learning_path_id);
CREATE INDEX IF NOT EXISTS idx_mcqs_unit ON mcqs(unit_id);
CREATE INDEX IF NOT EXISTS idx_user_progress_user ON user_progress(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_user ON user_sessions(user_id);

-- Insert sample data for demonstration
-- Learning Paths
INSERT INTO learning_paths (title, description, difficulty_level, estimated_duration) VALUES
('Python Programming Basics', 'Learn the fundamentals of Python programming language. Perfect for beginners with no prior programming experience.', 'Beginner', '4 weeks'),
('Web Development with Flask', 'Build modern web applications using the Flask framework. Learn routing, templates, and database integration.', 'Intermediate', '6 weeks'),
('Machine Learning Fundamentals', 'Introduction to machine learning concepts, algorithms, and practical applications using Python.', 'Advanced', '8 weeks'),
('Data Science Essentials', 'Master data analysis, visualization, and statistical methods for data-driven decision making.', 'Intermediate', '5 weeks'),
('DevOps and Cloud Computing', 'Learn containerization, CI/CD pipelines, and cloud deployment strategies.', 'Advanced', '7 weeks')
ON CONFLICT DO NOTHING;

-- Units for Python Programming Basics (assuming learning_path_id = 1)
INSERT INTO units (learning_path_id, title, content, learning_objectives, order_index) VALUES
(1, 'Introduction to Programming', 
'<h4>Welcome to Programming!</h4>
<p>Programming is the process of creating a set of instructions that tell a computer how to perform a task. Programming can be done using a variety of computer programming languages, such as Python, JavaScript, Java, and many others.</p>
<p>In this unit, you''ll learn the basic concepts that form the foundation of all programming languages. By the end of this unit, you''ll understand what programming is and why it''s such a powerful tool for solving problems.</p>
<h5>What is Python?</h5>
<p>Python is a high-level, interpreted programming language known for its simplicity and readability. It was created by Guido van Rossum and first released in 1991. Python''s philosophy emphasizes code readability and simplicity, making it an excellent choice for beginners.</p>
<h5>Why Learn Python?</h5>
<ul>
  <li><strong>Easy to learn:</strong> Python has a simple syntax that mimics natural language</li>
  <li><strong>Versatile:</strong> Used in web development, data science, AI, automation, and more</li>
  <li><strong>Large community:</strong> Extensive libraries and community support</li>
  <li><strong>High demand:</strong> One of the most popular programming languages in the job market</li>
</ul>
<h5>Setting Up Your Environment</h5>
<p>To start programming in Python, you''ll need to install Python on your computer. You can download it from the official website at python.org. We also recommend using an IDE (Integrated Development Environment) like PyCharm, VS Code, or even the built-in IDLE that comes with Python.</p>', 
'Understand what programming is and its importance
Learn about Python and its advantages
Set up a Python development environment
Write your first Python program
Understand the concept of syntax and semantics', 1),

(1, 'Variables and Data Types', 
'<h4>Understanding Variables and Data Types</h4>
<p>Variables are containers for storing data values. Think of a variable as a labeled box where you can store information that you want to use later in your program.</p>
<h5>Creating Variables</h5>
<p>In Python, creating a variable is simple. You just assign a value to a name:</p>
<pre><code>name = "Alice"
age = 25
height = 5.6
is_student = True</code></pre>
<h5>Data Types</h5>
<p>Python has several built-in data types:</p>
<ul>
  <li><strong>String (str):</strong> Text data, enclosed in quotes</li>
  <li><strong>Integer (int):</strong> Whole numbers</li>
  <li><strong>Float:</strong> Decimal numbers</li>
  <li><strong>Boolean (bool):</strong> True or False values</li>
  <li><strong>List:</strong> Ordered collection of items</li>
  <li><strong>Dictionary (dict):</strong> Key-value pairs</li>
</ul>
<h5>Type Checking</h5>
<p>You can check the type of a variable using the type() function:</p>
<pre><code>print(type(name))      # <class ''str''>
print(type(age))       # <class ''int''>
print(type(height))    # <class ''float''>
print(type(is_student))# <class ''bool''></code></pre>
<h5>Variable Naming Rules</h5>
<ul>
  <li>Must start with a letter or underscore</li>
  <li>Can contain letters, numbers, and underscores</li>
  <li>Case-sensitive (age and Age are different)</li>
  <li>Cannot use Python keywords (like if, for, while)</li>
</ul>', 
'Learn how to create and use variables
Understand different data types in Python
Practice variable naming conventions
Master type checking and type conversion
Work with strings, numbers, and booleans', 2),

(1, 'Control Structures', 
'<h4>Control Flow in Programming</h4>
<p>Control structures allow you to control the flow of execution in your programs. They determine which parts of your code run, when they run, and how many times they run.</p>
<h5>Conditional Statements (if, elif, else)</h5>
<p>Conditional statements let your program make decisions:</p>
<pre><code>age = 18
if age >= 18:
    print("You are an adult")
elif age >= 13:
    print("You are a teenager")
else:
    print("You are a child")</code></pre>
<h5>Loops</h5>
<p>Loops allow you to repeat code multiple times:</p>
<p><strong>For loops</strong> - when you know how many times to repeat:</p>
<pre><code>for i in range(5):
    print(f"Number: {i}")

fruits = ["apple", "banana", "orange"]
for fruit in fruits:
    print(f"I like {fruit}")</code></pre>
<p><strong>While loops</strong> - when you want to repeat until a condition is met:</p>
<pre><code>count = 0
while count < 5:
    print(f"Count: {count}")
    count += 1</code></pre>
<h5>Break and Continue</h5>
<p>You can control loop execution with break and continue:</p>
<pre><code>for i in range(10):
    if i == 3:
        continue  # Skip this iteration
    if i == 7:
        break     # Exit the loop
    print(i)</code></pre>
<h5>Nested Structures</h5>
<p>You can nest control structures inside each other for more complex logic.</p>', 
'Master if-else conditional statements
Understand and use for and while loops
Learn about break and continue statements
Practice nested control structures
Solve problems using control flow', 3);

-- Units for Web Development with Flask (assuming learning_path_id = 2)
INSERT INTO units (learning_path_id, title, content, learning_objectives, order_index) VALUES
(2, 'Introduction to Web Development', 
'<h4>Welcome to Web Development!</h4>
<p>Web development is the process of building websites and web applications. It involves both frontend (what users see) and backend (server-side) development.</p>
<h5>What is Flask?</h5>
<p>Flask is a lightweight web framework for Python. It''s designed to make getting started with web development quick and easy, while being flexible enough to scale up to complex applications.</p>
<h5>Setting Up Flask</h5>
<pre><code>pip install Flask</code></pre>
<h5>Your First Flask App</h5>
<pre><code>from flask import Flask

app = Flask(__name__)

@app.route("/")
def hello_world():
    return "<h1>Hello, World!</h1>"

if __name__ == "__main__":
    app.run(debug=True)</code></pre>', 
'Understand web development concepts
Learn about Flask framework
Set up a Flask development environment
Create your first web application
Understand routes and views', 1),

(2, 'Flask Routing and Templates', 
'<h4>Advanced Routing and Template System</h4>
<p>Learn how to create dynamic routes and use Jinja2 templates to build interactive web pages.</p>
<h5>Dynamic Routes</h5>
<pre><code>@app.route("/user/<name>")
def user_profile(name):
    return f"<h1>Welcome, {name}!</h1>"

@app.route("/post/<int:post_id>")
def show_post(post_id):
    return f"<h1>Post #{post_id}</h1>"</code></pre>
<h5>Using Templates</h5>
<p>Templates allow you to separate your HTML from your Python code:</p>
<pre><code># app.py
from flask import render_template

@app.route("/")
def index():
    return render_template("index.html", title="My Website")</code></pre>', 
'Master Flask routing system
Learn template inheritance
Work with dynamic content
Handle URL parameters
Build interactive web pages', 2);

-- MCQs for the units
INSERT INTO mcqs (unit_id, question, options, correct_answer, explanation) VALUES
-- MCQs for "Introduction to Programming"
(1, 'What is the main purpose of programming?', 
'["To make computers look pretty", "To create instructions for computers to follow", "To break computers", "To make computers slower"]', 
1, 'Programming is fundamentally about creating a set of instructions that tell a computer how to perform specific tasks and solve problems.'),

(1, 'Which of the following best describes Python?', 
'["A type of snake", "A high-level, interpreted programming language", "A web browser", "A database system"]', 
1, 'Python is a high-level, interpreted programming language known for its simplicity, readability, and versatility across many domains.'),

(1, 'What is an IDE?', 
'["Internet Development Environment", "Integrated Development Environment", "Internal Data Engine", "Independent Design Element"]', 
1, 'An IDE (Integrated Development Environment) is a software application that provides comprehensive facilities for software development, including code editing, debugging, and testing tools.'),

-- MCQs for "Variables and Data Types"
(2, 'Which of the following is a valid variable name in Python?', 
'["2variable", "variable-name", "variable_name", "variable name"]', 
2, 'Variable names in Python must start with a letter or underscore, and can contain letters, numbers, and underscores. Spaces and hyphens are not allowed.'),

(2, 'What data type is the value True in Python?', 
'["String", "Integer", "Float", "Boolean"]', 
3, 'True (and False) are Boolean values in Python, representing logical true and false states.'),

(2, 'How do you check the data type of a variable in Python?', 
'["datatype(variable)", "type(variable)", "typeof(variable)", "variable.type()"]', 
1, 'The type() function in Python returns the data type of the variable passed to it.'),

-- MCQs for "Control Structures"
(3, 'What will this code print?\nif 5 > 3:\n    print("True")\nelse:\n    print("False")', 
'["True", "False", "Error", "Nothing"]', 
0, 'Since 5 is greater than 3, the condition is true, so "True" will be printed.'),

(3, 'Which loop is best when you know exactly how many times you want to repeat something?', 
'["while loop", "for loop", "do-while loop", "infinite loop"]', 
1, 'For loops are ideal when you know the exact number of iterations needed, such as when iterating over a range or a collection.'),

(3, 'What does the "break" statement do in a loop?', 
'["Skips the current iteration", "Exits the loop completely", "Restarts the loop", "Pauses the loop"]', 
1, 'The break statement immediately exits the current loop, regardless of whether the loop condition is still true.');

-- Create context database tables (for pgvector integration)
-- Note: This assumes you have a separate database for context/embeddings
-- You may need to run this in your pgvector-enabled database

-- Uncomment the following if setting up pgvector database:
/*
-- Enable pgvector extension (run this in your context database)
CREATE EXTENSION IF NOT EXISTS vector;

-- Wiki embeddings table for context storage
CREATE TABLE IF NOT EXISTS wiki_embeddings (
    id SERIAL PRIMARY KEY,
    content TEXT NOT NULL,
    embedding vector(1536), -- OpenAI embedding dimension
    metadata JSONB,
    source_url VARCHAR(500),
    title VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index for fast similarity search
CREATE INDEX IF NOT EXISTS idx_wiki_embeddings_vector 
ON wiki_embeddings USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Sample context data (you would populate this with your actual wiki content)
INSERT INTO wiki_embeddings (content, metadata, source_url, title) VALUES
('Python is a high-level programming language. It emphasizes code readability and simplicity.', 
'{"topic": "python_basics", "difficulty": "beginner"}',
'https://wiki.example.com/python_intro',
'Python Programming Introduction'),

('Flask is a micro web framework written in Python. It is classified as a microframework because it does not require particular tools or libraries.',
'{"topic": "flask_basics", "difficulty": "intermediate"}', 
'https://wiki.example.com/flask_intro',
'Flask Web Framework Overview');
*/

-- Create a function to update timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for automatic timestamp updates
CREATE TRIGGER update_learning_paths_updated_at BEFORE UPDATE ON learning_paths 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_units_updated_at BEFORE UPDATE ON units 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_mcqs_updated_at BEFORE UPDATE ON mcqs 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Useful queries for monitoring and analytics
-- (You can use these to check the system status)

-- View to get learning path completion statistics
CREATE OR REPLACE VIEW learning_path_stats AS
SELECT 
    lp.id,
    lp.title,
    lp.difficulty_level,
    COUNT(DISTINCT u.id) as total_units,
    COUNT(DISTINCT us.user_id) as enrolled_users,
    COUNT(DISTINCT CASE WHEN us.status = 'completed' THEN us.user_id END) as completed_users,
    ROUND(
        (COUNT(DISTINCT CASE WHEN us.status = 'completed' THEN us.user_id END) * 100.0 / 
         NULLIF(COUNT(DISTINCT us.user_id), 0)), 2
    ) as completion_rate
FROM learning_paths lp
LEFT JOIN units u ON lp.id = u.learning_path_id
LEFT JOIN user_sessions us ON lp.id = us.learning_path_id
GROUP BY lp.id, lp.title, lp.difficulty_level
ORDER BY lp.id;

-- View to get user progress details
CREATE OR REPLACE VIEW user_progress_details AS
SELECT 
    up.user_id,
    lp.title as learning_path,
    u.title as unit_title,
    up.score,
    up.completed_at,
    up.attempts,
    up.time_spent
FROM user_progress up
JOIN units u ON up.unit_id = u.id
JOIN learning_paths lp ON u.learning_path_id = lp.id
ORDER BY up.user_id, lp.id, u.order_index;

COMMIT;
