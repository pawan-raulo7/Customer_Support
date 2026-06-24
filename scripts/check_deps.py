import os
import requests
import json
import sys
from dotenv import load_dotenv

# Ensure project root is in sys.path for relative imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Optional imports for connectivity testing
try:
    import redis
except ImportError:
    redis = None

try:
    import mysql.connector as db_driver
except ImportError:
    db_driver = None

load_dotenv()

def print_section(title):
    print(f"\n--- {title} ---")

def check_env():
    print_section("Environment Check")
    env_path = os.path.join(os.getcwd(), ".env")
    if os.path.exists(env_path):
        print(f"✅ .env file found at {env_path}")
    else:
        print("⚠️ .env file NOT found in the current directory.")

def check_redis():
    print_section("Checking Redis")
    if not redis:
        print("❌ 'redis-py' package is not installed.")
        return

    host = os.getenv("REDIS_HOST", "localhost")
    port = os.getenv("REDIS_PORT", 6379)
    try:
        r = redis.Redis(
            host=host,
            port=int(port),
            socket_timeout=5,
            decode_responses=True
        )
        r.ping()
        print(f"✅ Redis is reachable at {host}:{port}")
    except Exception as e:
        print(f"❌ Redis failed at {host}:{port}: {e}")

def check_ollama():
    print_section("Checking Ollama")
    url = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
    model = os.getenv("OLLAMA_MODEL", "mistral")
    
    print(f"Testing connectivity to Ollama at {url}...")
    try:
        # Simple health check or version check
        base_url = url.split("/api/")[0]
        resp = requests.get(base_url, timeout=5)
        if resp.status_code == 200:
            print("✅ Ollama server is running.")
        else:
            print(f"⚠️ Ollama server returned status: {resp.status_code}")
        
        # Test model availability
        tag_url = f"{base_url}/api/tags"
        resp = requests.get(tag_url, timeout=5)
        if resp.status_code == 200:
            models = [m['name'] for m in resp.json().get('models', [])]
            if any(model in m for m in models):
                print(f"✅ Model '{model}' is installed.")
            else:
                print(f"⚠️ Model '{model}' not found in installed tags: {models}")
        
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")

def check_db():
    print_section("Checking Database")
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("ℹ️ DATABASE_URL not set. (System might be using Mock/SQLite mode)")
        return
    
    if not db_driver:
        print("❌ 'mysql-connector-python' package is not installed.")
        return

    print(f"Attempting connection to MySQL database...")
    try:
        # Simple parsing for display (don't show password)
        if "@" in db_url:
            display_url = db_url.split("@")[-1]
            print(f"Connecting to: {display_url}")
        
        from utils.db import get_conn
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("SELECT 1;")
        cur.fetchone()
        print("✅ MySQL Database connection successful.")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ Database failed: {e}")

def check_packages():
    print_section("Checking Core Packages")
    required = ["langgraph", "langsmith", "mysql.connector", "redis", "requests", "sentence_transformers"]
    for pkg in required:
        try:
            __import__(pkg.replace("-", "_"))
            print(f"✅ Package '{pkg}' is installed.")
        except ImportError:
            print(f"❌ Package '{pkg}' is NOT installed.")

if __name__ == "__main__":
    check_env()
    check_packages()
    check_ollama()
    check_redis()
    check_db()
    print("\n--- Diagnostic Complete ---")
