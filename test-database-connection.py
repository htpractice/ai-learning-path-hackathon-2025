#!/usr/bin/env python3
"""
Database Connection Test Script for AI Learning Management System
Tests connectivity to both curriculum and vector databases
"""

import os
import sys
import time
import subprocess
from dotenv import load_dotenv

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_status(message, status="info"):
    """Print colored status messages"""
    colors = {
        "success": Colors.GREEN,
        "error": Colors.RED,
        "warning": Colors.YELLOW,
        "info": Colors.BLUE
    }
    color = colors.get(status, Colors.BLUE)
    print(f"{color}[{status.upper()}]{Colors.END} {message}")

def check_prerequisites():
    """Check if required packages are installed"""
    print_status("Checking prerequisites...", "info")
    
    try:
        import psycopg2
        print_status("✅ psycopg2 is installed", "success")
    except ImportError:
        print_status("❌ psycopg2 is not installed. Run: pip install psycopg2-binary", "error")
        return False
    
    try:
        from dotenv import load_dotenv
        print_status("✅ python-dotenv is installed", "success")
    except ImportError:
        print_status("❌ python-dotenv is not installed. Run: pip install python-dotenv", "error")
        return False
    
    return True

def load_config():
    """Load database configuration from .env file"""
    print_status("Loading configuration from .env file...", "info")
    
    if not os.path.exists('.env'):
        print_status("❌ .env file not found. Please create it first.", "error")
        return None
    
    load_dotenv()
    
    config = {
        'curriculum_db': {
            'host': os.getenv('POSTGRES_HOST'),
            'database': os.getenv('POSTGRES_DB', 'curriculum_db'),
            'user': os.getenv('POSTGRES_USER', 'postgres'),
            'password': os.getenv('POSTGRES_PASSWORD'),
            'port': os.getenv('POSTGRES_PORT', 5432)
        },
        'vector_db': {
            'host': os.getenv('VECTOR_HOST'),
            'database': os.getenv('VECTOR_DB', 'context_db'),
            'user': os.getenv('VECTOR_USER', 'postgres'),
            'password': os.getenv('VECTOR_PASSWORD'),
            'port': os.getenv('VECTOR_PORT', 5432)
        }
    }
    
    # Validate required fields
    missing_fields = []
    for db_name, db_config in config.items():
        for field, value in db_config.items():
            if not value:
                missing_fields.append(f"{db_name}.{field}")
    
    if missing_fields:
        print_status(f"❌ Missing configuration: {', '.join(missing_fields)}", "error")
        return None
    
    print_status("✅ Configuration loaded successfully", "success")
    return config

def test_connection(db_config, db_name):
    """Test connection to a specific database"""
    print_status(f"Testing connection to {db_name}...", "info")
    
    try:
        import psycopg2
        
        # Attempt connection
        conn = psycopg2.connect(
            host=db_config['host'],
            database=db_config['database'],
            user=db_config['user'],
            password=db_config['password'],
            port=db_config['port'],
            connect_timeout=10
        )
        
        # Test basic functionality
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        
        print_status(f"✅ Connected to {db_name}", "success")
        print_status(f"   Database: {db_config['database']}", "info")
        print_status(f"   Host: {db_config['host']}:{db_config['port']}", "info")
        print_status(f"   Version: {version[:50]}...", "info")
        
        cursor.close()
        conn.close()
        return True
        
    except psycopg2.OperationalError as e:
        print_status(f"❌ Connection failed to {db_name}: {str(e)}", "error")
        return False
    except Exception as e:
        print_status(f"❌ Unexpected error for {db_name}: {str(e)}", "error")
        return False

def test_pgvector_extension(db_config):
    """Test if pgvector extension is available"""
    print_status("Testing pgvector extension...", "info")
    
    try:
        import psycopg2
        
        conn = psycopg2.connect(
            host=db_config['host'],
            database=db_config['database'],
            user=db_config['user'],
            password=db_config['password'],
            port=db_config['port']
        )
        
        cursor = conn.cursor()
        
        # Check if vector extension exists
        cursor.execute("""
            SELECT EXISTS(
                SELECT 1 FROM pg_extension WHERE extname = 'vector'
            );
        """)
        
        has_vector = cursor.fetchone()[0]
        
        if has_vector:
            print_status("✅ pgvector extension is installed", "success")
            
            # Test vector functionality
            try:
                cursor.execute("SELECT '[1,2,3]'::vector;")
                result = cursor.fetchone()[0]
                print_status(f"✅ Vector functionality working: {result}", "success")
                vector_working = True
            except Exception as e:
                print_status(f"❌ Vector functionality error: {str(e)}", "error")
                vector_working = False
        else:
            print_status("❌ pgvector extension not found", "error")
            print_status("   Run: CREATE EXTENSION vector;", "warning")
            vector_working = False
        
        cursor.close()
        conn.close()
        return vector_working
        
    except Exception as e:
        print_status(f"❌ Error testing pgvector: {str(e)}", "error")
        return False

def test_curriculum_tables(db_config):
    """Test if curriculum tables exist and have data"""
    print_status("Testing curriculum database tables...", "info")
    
    try:
        import psycopg2
        
        conn = psycopg2.connect(
            host=db_config['host'],
            database=db_config['database'],
            user=db_config['user'],
            password=db_config['password'],
            port=db_config['port']
        )
        
        cursor = conn.cursor()
        
        # Check required tables
        required_tables = ['learning_paths', 'units', 'mcqs', 'user_progress']
        existing_tables = []
        
        for table in required_tables:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = %s
                );
            """, (table,))
            
            if cursor.fetchone()[0]:
                existing_tables.append(table)
                
                # Get row count
                cursor.execute(f"SELECT COUNT(*) FROM {table};")
                count = cursor.fetchone()[0]
                print_status(f"✅ Table '{table}' exists with {count} rows", "success")
            else:
                print_status(f"❌ Table '{table}' not found", "error")
        
        cursor.close()
        conn.close()
        
        if len(existing_tables) == len(required_tables):
            print_status("✅ All curriculum tables found", "success")
            return True
        else:
            print_status("❌ Some curriculum tables missing. Run database_setup.sql", "warning")
            return False
            
    except Exception as e:
        print_status(f"❌ Error testing curriculum tables: {str(e)}", "error")
        return False

def test_performance(db_config, db_name):
    """Test basic database performance"""
    print_status(f"Testing {db_name} performance...", "info")
    
    try:
        import psycopg2
        import time
        
        conn = psycopg2.connect(
            host=db_config['host'],
            database=db_config['database'],
            user=db_config['user'],
            password=db_config['password'],
            port=db_config['port']
        )
        
        cursor = conn.cursor()
        
        # Simple performance test
        start_time = time.time()
        cursor.execute("SELECT COUNT(*) FROM pg_stat_activity;")
        result = cursor.fetchone()[0]
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        print_status(f"✅ Query response time: {response_time:.2f}ms", "success")
        print_status(f"   Active connections: {result}", "info")
        
        cursor.close()
        conn.close()
        
        return response_time < 1000  # Consider good if under 1 second
        
    except Exception as e:
        print_status(f"❌ Error testing performance: {str(e)}", "error")
        return False

def main():
    """Main test function"""
    print_status("🧪 AI Learning Management System - Database Connection Test", "info")
    print("=" * 60)
    
    # Check prerequisites
    if not check_prerequisites():
        print_status("❌ Prerequisites check failed", "error")
        sys.exit(1)
    
    # Load configuration
    config = load_config()
    if not config:
        print_status("❌ Configuration loading failed", "error")
        sys.exit(1)
    
    print("\n" + "=" * 60)
    
    # Test connections
    curriculum_ok = test_connection(config['curriculum_db'], "Curriculum Database")
    vector_ok = test_connection(config['vector_db'], "Vector Database")
    
    print("\n" + "=" * 60)
    
    # Test specific functionality
    results = []
    
    if curriculum_ok:
        curriculum_tables_ok = test_curriculum_tables(config['curriculum_db'])
        curriculum_perf_ok = test_performance(config['curriculum_db'], "curriculum")
        results.extend([curriculum_tables_ok, curriculum_perf_ok])
    
    if vector_ok:
        vector_ext_ok = test_pgvector_extension(config['vector_db'])
        vector_perf_ok = test_performance(config['vector_db'], "vector")
        results.extend([vector_ext_ok, vector_perf_ok])
    
    print("\n" + "=" * 60)
    
    # Summary
    total_tests = 2 + len(results)  # 2 connection tests + functionality tests
    passed_tests = sum([curriculum_ok, vector_ok] + results)
    
    print_status(f"📊 Test Summary: {passed_tests}/{total_tests} tests passed", "info")
    
    if curriculum_ok and vector_ok and all(results):
        print_status("🎉 All tests passed! Your database infrastructure is ready.", "success")
        print_status("Next steps:", "info")
        print("   1. Update your application .env file")
        print("   2. Start your Flask application")
        print("   3. Test the learning management system")
        return 0
    else:
        print_status("❌ Some tests failed. Please check the errors above.", "error")
        print_status("Common solutions:", "warning")
        print("   1. Wait for ECS service to be fully healthy")
        print("   2. Check security group settings")
        print("   3. Verify database credentials")
        print("   4. Run database setup scripts")
        return 1

if __name__ == "__main__":
    sys.exit(main())
