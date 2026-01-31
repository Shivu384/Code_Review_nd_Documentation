"""Test script for validating all credentials and connections."""
import asyncio
import sys
import os
from pathlib import Path
from typing import Dict, List, Tuple
import jwt
import time

# Import required dependencies
try:
    from openai import AsyncOpenAI
except ImportError:
    AsyncOpenAI = None

try:
    from anthropic import AsyncAnthropic
except ImportError:
    AsyncAnthropic = None

try:
    import asyncpg
except ImportError:
    asyncpg = None

try:
    import redis.asyncio as redis
except ImportError:
    redis = None

try:
    from botocore.exceptions import ClientError, NoCredentialsError
    import boto3
except ImportError:
    boto3 = None
    ClientError = None
    NoCredentialsError = None

# Try to import settings, handle missing .env file gracefully
try:
    from pydantic import ValidationError
except ImportError:
    try:
        from pydantic_core import ValidationError
    except ImportError:
        ValidationError = Exception

try:
    from config import settings
except ValidationError as e:
    # Check if .env file exists
    env_file = Path(".env")
    if not env_file.exists():
        print("\n❌ Error: .env file not found!")
        print("\nPlease create a .env file by copying env.example:")
        print("  Windows: copy env.example .env")
        print("  Linux/Mac: cp env.example .env")
        print("\nThen edit .env with your actual credentials.\n")
        sys.exit(1)
    else:
        # Parse validation errors to show missing fields
        print("\n❌ Error: Missing required environment variables!")
        print("\nThe following required variables are missing from your .env file:\n")
        
        # Extract missing field names from error
        error_str = str(e)
        missing_fields = set()
        
        # Check for common required fields
        field_mapping = {
            "github_app_id": "GITHUB_APP_ID",
            "github_webhook_secret": "GITHUB_WEBHOOK_SECRET",
            "openai_api_key": "OPENAI_API_KEY",
        }
        
        for field_name, env_name in field_mapping.items():
            if field_name in error_str.lower():
                missing_fields.add(env_name)
        
        # If we couldn't parse, show the error
        if not missing_fields:
            print("  Unable to parse specific fields. Error details:")
            print(f"  {error_str}")
        else:
            for field in sorted(missing_fields):
                print(f"  - {field}")
        
        print("\nPlease add these to your .env file and try again.")
        print("See env.example for the expected format.\n")
        sys.exit(1)
except Exception as e:
    print(f"\n❌ Error loading configuration: {str(e)}\n")
    sys.exit(1)


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class CredentialTester:
    """Test all credentials and connections."""
    
    def __init__(self):
        self.results: List[Tuple[str, bool, str]] = []
    
    def log_result(self, test_name: str, success: bool, message: str = ""):
        """Log test result."""
        self.results.append((test_name, success, message))
        status = f"{Colors.GREEN}✓ PASS{Colors.RESET}" if success else f"{Colors.RED}✗ FAIL{Colors.RESET}"
        print(f"{status} {test_name}")
        if message:
            indent = " " * (len(status) + 1)
            print(f"{indent}{Colors.YELLOW}{message}{Colors.RESET}")
    
    def test_github_app_id(self) -> bool:
        """Test GitHub App ID is set and valid format."""
        try:
            app_id = settings.github_app_id
            if not app_id or app_id == "your_app_id":
                self.log_result("GitHub App ID", False, "GitHub App ID is not set or using placeholder")
                return False
            
            # GitHub App IDs are numeric
            try:
                int(app_id)
                self.log_result("GitHub App ID", True, f"App ID: {app_id}")
                return True
            except ValueError:
                self.log_result("GitHub App ID", False, f"Invalid format: {app_id} (should be numeric)")
                return False
        except Exception as e:
            self.log_result("GitHub App ID", False, f"Error: {str(e)}")
            return False
    
    def test_github_private_key(self) -> bool:
        """Test GitHub private key file exists and is valid."""
        try:
            key_path = Path(settings.github_app_private_key_path)
            
            if not key_path.exists():
                self.log_result("GitHub Private Key File", False, 
                              f"File not found: {key_path.absolute()}")
                return False
            
            # Try to read and parse the key
            with open(key_path, "r") as f:
                key_content = f.read()
            
            if not key_content.strip():
                self.log_result("GitHub Private Key File", False, "File is empty")
                return False
            
            # Try to load as RSA key
            try:
                import cryptography.hazmat.primitives.serialization as serialization
                from cryptography.hazmat.backends import default_backend
                
                # Try to load the private key
                private_key = serialization.load_pem_private_key(
                    key_content.encode(),
                    password=None,
                    backend=default_backend()
                )
                
                # Try to generate a JWT token to verify it works
                now = int(time.time())
                payload = {
                    "iat": now - 60,
                    "exp": now + 600,
                    "iss": settings.github_app_id,
                }
                
                token = jwt.encode(payload, key_content, algorithm="RS256")
                if token:
                    self.log_result("GitHub Private Key File", True, 
                                  f"Valid RSA key at: {key_path.absolute()}")
                    return True
                else:
                    self.log_result("GitHub Private Key File", False, 
                                  "Failed to generate JWT token")
                    return False
                    
            except Exception as e:
                self.log_result("GitHub Private Key File", False, 
                              f"Invalid key format: {str(e)}")
                return False
                
        except Exception as e:
            self.log_result("GitHub Private Key File", False, f"Error: {str(e)}")
            return False
    
    def test_github_webhook_secret(self) -> bool:
        """Test GitHub webhook secret is set."""
        try:
            secret = settings.github_webhook_secret
            if not secret or secret == "your_webhook_secret":
                self.log_result("GitHub Webhook Secret", False, 
                              "Webhook secret is not set or using placeholder")
                return False
            
            if len(secret) < 10:
                self.log_result("GitHub Webhook Secret", False, 
                              "Webhook secret seems too short (should be at least 10 characters)")
                return False
            
            self.log_result("GitHub Webhook Secret", True, 
                          f"Secret set (length: {len(secret)} characters)")
            return True
        except Exception as e:
            self.log_result("GitHub Webhook Secret", False, f"Error: {str(e)}")
            return False
    
    async def test_database_connection(self) -> bool:
        """Test PostgreSQL database connection."""
        if asyncpg is None:
            self.log_result("Database Connection", False, 
                          "asyncpg not installed. Install with: pip install asyncpg")
            return False
        
        try:
            # Parse connection string
            db_url = settings.database_url
            if not db_url.startswith("postgresql+asyncpg://"):
                self.log_result("Database Connection", False, 
                              "Invalid database URL format (should start with postgresql+asyncpg://)")
                return False
            
            # Extract connection details
            conn_str = db_url.replace("postgresql+asyncpg://", "postgresql://")
            
            # Try to connect
            try:
                conn = await asyncpg.connect(conn_str, timeout=5)
                await conn.execute("SELECT 1")
                await conn.close()
                self.log_result("Database Connection", True, 
                              f"Connected to: {db_url.split('@')[-1] if '@' in db_url else 'database'}")
                return True
            except Exception as e:
                self.log_result("Database Connection", False, 
                              f"Connection failed: {str(e)}")
                return False
                
        except Exception as e:
            self.log_result("Database Connection", False, f"Error: {str(e)}")
            return False
    
    async def test_redis_connection(self) -> bool:
        """Test Redis connection."""
        if redis is None:
            self.log_result("Redis Connection", False, 
                          "redis not installed. Install with: pip install redis")
            return False
        
        try:
            redis_url = settings.redis_url
            client = await redis.from_url(redis_url, decode_responses=True, socket_connect_timeout=5)
            
            # Test connection
            result = await client.ping()
            await client.aclose()
            
            if result:
                self.log_result("Redis Connection", True, f"Connected to: {redis_url}")
                return True
            else:
                self.log_result("Redis Connection", False, "Ping failed")
                return False
                
        except Exception as e:
            self.log_result("Redis Connection", False, f"Connection failed: {str(e)}")
            return False
    
    async def test_openai_api_key(self) -> bool:
        """Test OpenAI API key."""
        if AsyncOpenAI is None:
            self.log_result("OpenAI API Key", False, 
                          "openai not installed. Install with: pip install openai")
            return False
        
        try:
            api_key = settings.openai_api_key
            if not api_key or api_key == "your_openai_api_key":
                self.log_result("OpenAI API Key", False, 
                              "API key is not set or using placeholder")
                return False
            
            if not api_key.startswith("sk-"):
                self.log_result("OpenAI API Key", False, 
                              "Invalid format (should start with 'sk-')")
                return False
            
            # Try to make a simple API call
            try:
                client = AsyncOpenAI(api_key=api_key)
                # Make a minimal test call
                response = await client.models.list()
                models = [model.id for model in response.data] if hasattr(response, 'data') else []
                self.log_result("OpenAI API Key", True, 
                              f"Valid key, {len(models)} models available")
                return True
            except Exception as e:
                error_msg = str(e)
                if "401" in error_msg or "Unauthorized" in error_msg:
                    self.log_result("OpenAI API Key", False, "Invalid or expired API key")
                else:
                    self.log_result("OpenAI API Key", False, f"API call failed: {error_msg}")
                return False
                
        except Exception as e:
            self.log_result("OpenAI API Key", False, f"Error: {str(e)}")
            return False
    
    async def test_anthropic_api_key(self) -> bool:
        """Test Anthropic API key (optional)."""
        if AsyncAnthropic is None:
            self.log_result("Anthropic API Key", True, 
                          "Anthropic library not installed (optional)")
            return True
        
        try:
            api_key = settings.anthropic_api_key
            if not api_key or api_key == "your_anthropic_api_key":
                self.log_result("Anthropic API Key", True, 
                              "Not set (optional - skipping)")
                return True
            
            if not api_key.startswith("sk-ant-"):
                self.log_result("Anthropic API Key", False, 
                              "Invalid format (should start with 'sk-ant-')")
                return False
            
            # Try to make a simple API call
            try:
                client = AsyncAnthropic(api_key=api_key)
                # List models
                models = await client.models.list()
                self.log_result("Anthropic API Key", True, 
                              f"Valid key, {len(models.data)} models available")
                return True
            except Exception as e:
                error_msg = str(e)
                if "401" in error_msg or "Unauthorized" in error_msg:
                    self.log_result("Anthropic API Key", False, "Invalid or expired API key")
                else:
                    self.log_result("Anthropic API Key", False, f"API call failed: {error_msg}")
                return False
                
        except Exception as e:
            self.log_result("Anthropic API Key", False, f"Error: {str(e)}")
            return False
    
    async def test_s3_credentials(self) -> bool:
        """Test S3/MinIO credentials (optional)."""
        if boto3 is None:
            self.log_result("S3/MinIO Credentials", True, 
                          "boto3 not installed (optional)")
            return True
        
        try:
            endpoint = settings.s3_endpoint_url
            access_key = settings.s3_access_key
            secret_key = settings.s3_secret_key
            
            if not endpoint or not access_key or not secret_key:
                self.log_result("S3/MinIO Credentials", True, 
                              "Not configured (optional - skipping)")
                return True
            
            # Try to connect to S3
            try:
                s3_client = boto3.client(
                    's3',
                    endpoint_url=endpoint,
                    aws_access_key_id=access_key,
                    aws_secret_access_key=secret_key
                )
                
                # Try to list buckets
                s3_client.list_buckets()
                self.log_result("S3/MinIO Credentials", True, 
                              f"Connected to: {endpoint}")
                return True
            except NoCredentialsError:
                self.log_result("S3/MinIO Credentials", False, "Invalid credentials")
                return False
            except ClientError as e:
                error_code = e.response.get('Error', {}).get('Code', 'Unknown')
                if error_code == 'InvalidAccessKeyId':
                    self.log_result("S3/MinIO Credentials", False, "Invalid access key")
                else:
                    self.log_result("S3/MinIO Credentials", False, 
                                  f"Connection error: {error_code}")
                return False
            except Exception as e:
                self.log_result("S3/MinIO Credentials", False, 
                              f"Connection failed: {str(e)}")
                return False
                
        except Exception as e:
            self.log_result("S3/MinIO Credentials", False, f"Error: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Run all credential tests."""
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}Credential Test Suite{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")
        
        # Required credentials
        print(f"{Colors.BOLD}Required Credentials:{Colors.RESET}\n")
        self.test_github_app_id()
        self.test_github_private_key()
        self.test_github_webhook_secret()
        await self.test_database_connection()
        await self.test_redis_connection()
        await self.test_openai_api_key()
        
        # Optional credentials
        print(f"\n{Colors.BOLD}Optional Credentials:{Colors.RESET}\n")
        await self.test_anthropic_api_key()
        await self.test_s3_credentials()
        
        # Summary
        print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
        print(f"{Colors.BOLD}Test Summary:{Colors.RESET}\n")
        
        total = len(self.results)
        passed = sum(1 for _, success, _ in self.results if success)
        failed = total - passed
        
        required_tests = [r for r in self.results if "Optional" not in r[0] and 
                         "Anthropic" not in r[0] and "S3" not in r[0]]
        required_passed = sum(1 for _, success, _ in required_tests if success)
        required_total = len(required_tests)
        
        print(f"Required Tests: {Colors.GREEN if required_passed == required_total else Colors.RED}"
              f"{required_passed}/{required_total} passed{Colors.RESET}")
        print(f"Optional Tests: {Colors.GREEN if failed == 0 or all(r[1] for r in self.results if 'Optional' in r[2] or 'Anthropic' in r[0] or 'S3' in r[0]) else Colors.YELLOW}"
              f"{passed - required_passed}/{total - required_total} passed{Colors.RESET}")
        print(f"Overall: {Colors.GREEN if failed == 0 else Colors.RED}{passed}/{total} passed{Colors.RESET}")
        
        if required_passed < required_total:
            print(f"\n{Colors.RED}{Colors.BOLD}❌ Some required credentials are missing or invalid!{Colors.RESET}")
            print(f"{Colors.YELLOW}Please fix the issues above before running the application.{Colors.RESET}\n")
            return False
        else:
            print(f"\n{Colors.GREEN}{Colors.BOLD}✓ All required credentials are valid!{Colors.RESET}\n")
            return True


async def main():
    """Main entry point."""
    tester = CredentialTester()
    success = await tester.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
