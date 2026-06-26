import requests
import sys
from datetime import datetime
import json

class NiveAITester:
    def __init__(self, base_url="https://nive-ultra.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, passed, details=""):
        """Log test result"""
        self.tests_run += 1
        if passed:
            self.tests_passed += 1
            print(f"✅ {name}")
        else:
            print(f"❌ {name}")
        if details:
            print(f"   {details}")
        self.test_results.append({"name": name, "passed": passed, "details": details})

    def test_health(self):
        """Test health endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            passed = response.status_code == 200
            self.log_test("Health Check", passed, f"Status: {response.status_code}")
            return passed
        except Exception as e:
            self.log_test("Health Check", False, f"Error: {str(e)}")
            return False

    def test_register(self, email=None, password=None, name=None):
        """Test registration with valid Gmail address"""
        if email is None:
            # Generate unique email for testing
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            email = f"test{timestamp}@gmail.com"
        if password is None:
            password = "StrongPass@2k24!"  # Strong password without sequential chars
        if name is None:
            name = "Test User"
        
        try:
            response = requests.post(
                f"{self.base_url}/auth/register",
                json={"email": email, "password": password, "name": name},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.token = data['access_token']
                    user_email = data['user'].get('email')
                    # Verify email matches what we sent
                    email_matches = user_email == email
                    self.log_test(
                        "Register with Gmail", 
                        email_matches, 
                        f"Registered {email}, returned {user_email}"
                    )
                    return email_matches
                else:
                    self.log_test("Register with Gmail", False, "Missing access_token or user in response")
                    return False
            else:
                error_detail = response.json().get('detail', 'Unknown error') if response.text else 'No response'
                self.log_test(
                    "Register with Gmail", 
                    False, 
                    f"Status: {response.status_code}, Error: {error_detail}"
                )
                return False
        except Exception as e:
            self.log_test("Register with Gmail", False, f"Error: {str(e)}")
            return False

    def test_login(self, email="demo@niveai.com", password="demo123"):
        """Test login and get token"""
        try:
            response = requests.post(
                f"{self.base_url}/auth/login",
                json={"email": email, "password": password},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data:
                    self.token = data['access_token']
                    self.log_test("Login", True, f"Token received for {email}")
                    return True
                else:
                    self.log_test("Login", False, "No access_token in response")
                    return False
            else:
                self.log_test("Login", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Login", False, f"Error: {str(e)}")
            return False

    def test_get_models(self):
        """Test models endpoint"""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=10)
            if response.status_code == 200:
                data = response.json()
                models = data.get('models', [])
                expected_models = ['ultra', 'pro', 'balanced', 'compact', 'fast']
                found_models = [m['key'] for m in models]
                passed = all(m in found_models for m in expected_models)
                self.log_test("Get Models", passed, f"Found {len(models)} models: {found_models}")
                return passed
            else:
                self.log_test("Get Models", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Models", False, f"Error: {str(e)}")
            return False

    def test_get_solutions(self):
        """Test solutions endpoint"""
        try:
            response = requests.get(f"{self.base_url}/solutions", timeout=10)
            if response.status_code == 200:
                data = response.json()
                chat_sols = data.get('chat', [])
                code_sols = data.get('code', [])
                marketing_sols = data.get('marketing', [])
                
                # Check for expected solution types
                code_keys = [s['key'] for s in code_sols]
                marketing_keys = [s['key'] for s in marketing_sols]
                
                has_code = 'code_generate' in code_keys
                has_marketing = 'marketing_content' in marketing_keys
                
                passed = has_code and has_marketing
                self.log_test(
                    "Get Solutions", 
                    passed, 
                    f"Chat: {len(chat_sols)}, Code: {len(code_sols)}, Marketing: {len(marketing_sols)}"
                )
                return passed
            else:
                self.log_test("Get Solutions", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Solutions", False, f"Error: {str(e)}")
            return False

    def test_get_pricing(self):
        """Test pricing plans endpoint"""
        try:
            response = requests.get(f"{self.base_url}/pricing/plans", timeout=10)
            if response.status_code == 200:
                data = response.json()
                plans = data.get('plans', [])
                credit_packs = data.get('credit_packs', [])
                
                plan_ids = [p['id'] for p in plans]
                expected_plans = ['free', 'starter', 'pro', 'unlimited']
                passed = all(p in plan_ids for p in expected_plans)
                
                self.log_test(
                    "Get Pricing Plans", 
                    passed, 
                    f"Plans: {len(plans)}, Credit Packs: {len(credit_packs)}"
                )
                return passed
            else:
                self.log_test("Get Pricing Plans", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Pricing Plans", False, f"Error: {str(e)}")
            return False

    def test_get_subscription(self):
        """Test user subscription endpoint"""
        if not self.token:
            self.log_test("Get Subscription", False, "No token available")
            return False
        
        try:
            response = requests.get(
                f"{self.base_url}/user/subscription",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                has_credits = 'credits' in data
                has_plan = 'plan' in data
                passed = has_credits and has_plan
                self.log_test(
                    "Get Subscription", 
                    passed, 
                    f"Plan: {data.get('plan')}, Credits: {data.get('credits')}"
                )
                return passed
            else:
                self.log_test("Get Subscription", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Subscription", False, f"Error: {str(e)}")
            return False

    def test_get_conversations(self):
        """Test get conversations endpoint"""
        if not self.token:
            self.log_test("Get Conversations", False, "No token available")
            return False
        
        try:
            response = requests.get(
                f"{self.base_url}/conversations",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            passed = response.status_code == 200
            if passed:
                data = response.json()
                self.log_test("Get Conversations", True, f"Found {len(data)} conversations")
            else:
                self.log_test("Get Conversations", False, f"Status: {response.status_code}")
            return passed
        except Exception as e:
            self.log_test("Get Conversations", False, f"Error: {str(e)}")
            return False

    def test_create_conversation(self):
        """Test create conversation endpoint"""
        if not self.token:
            self.log_test("Create Conversation", False, "No token available")
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/conversations",
                headers={"Authorization": f"Bearer {self.token}"},
                json={"title": "Test Conversation", "solution_type": "code_generate"},
                timeout=10
            )
            passed = response.status_code == 200
            if passed:
                data = response.json()
                conv_id = data.get('id')
                self.log_test("Create Conversation", True, f"Created conversation: {conv_id}")
                return conv_id
            else:
                self.log_test("Create Conversation", False, f"Status: {response.status_code}")
                return None
        except Exception as e:
            self.log_test("Create Conversation", False, f"Error: {str(e)}")
            return None

    def test_chat_send_code_solution(self):
        """Test chat send with code_generate solution type"""
        if not self.token:
            self.log_test("Chat Send (Code)", False, "No token available")
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/send",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "conversation_id": None,
                    "model_key": "balanced",
                    "solution_type": "code_generate",
                    "message": "Write a hello world function in Python"
                },
                timeout=30,
                stream=True
            )
            
            if response.status_code == 200:
                # Read streaming response
                content = ""
                for line in response.iter_lines():
                    if line:
                        line_str = line.decode('utf-8')
                        if line_str.startswith('data: '):
                            data_str = line_str[6:]
                            if data_str != '[DONE]':
                                try:
                                    chunk = json.loads(data_str)
                                    if 'choices' in chunk and chunk['choices']:
                                        delta_content = chunk['choices'][0].get('delta', {}).get('content', '')
                                        content += delta_content
                                except:
                                    pass
                
                # Check if response contains code-related keywords
                has_code_keywords = any(kw in content.lower() for kw in ['def', 'function', 'python', 'print', 'hello'])
                self.log_test(
                    "Chat Send (Code Solution)", 
                    has_code_keywords, 
                    f"Response length: {len(content)}, Contains code: {has_code_keywords}"
                )
                return has_code_keywords
            else:
                self.log_test("Chat Send (Code Solution)", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Chat Send (Code Solution)", False, f"Error: {str(e)}")
            return False

    def test_chat_send_marketing_solution(self):
        """Test chat send with marketing_content solution type"""
        if not self.token:
            self.log_test("Chat Send (Marketing)", False, "No token available")
            return False
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/send",
                headers={"Authorization": f"Bearer {self.token}"},
                json={
                    "conversation_id": None,
                    "model_key": "balanced",
                    "solution_type": "marketing_content",
                    "message": "Write a tagline for an AI chatbot"
                },
                timeout=30,
                stream=True
            )
            
            if response.status_code == 200:
                # Read streaming response
                content = ""
                for line in response.iter_lines():
                    if line:
                        line_str = line.decode('utf-8')
                        if line_str.startswith('data: '):
                            data_str = line_str[6:]
                            if data_str != '[DONE]':
                                try:
                                    chunk = json.loads(data_str)
                                    if 'choices' in chunk and chunk['choices']:
                                        delta_content = chunk['choices'][0].get('delta', {}).get('content', '')
                                        content += delta_content
                                except:
                                    pass
                
                # Check if response is not empty
                has_content = len(content) > 10
                self.log_test(
                    "Chat Send (Marketing Solution)", 
                    has_content, 
                    f"Response length: {len(content)}"
                )
                return has_content
            else:
                self.log_test("Chat Send (Marketing Solution)", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Chat Send (Marketing Solution)", False, f"Error: {str(e)}")
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("\n" + "="*60)
        print("NIVE AI BACKEND TESTING")
        print("="*60 + "\n")
        
        # Basic tests
        print("🔍 Basic API Tests:")
        self.test_health()
        self.test_get_models()
        self.test_get_solutions()
        self.test_get_pricing()
        
        # Auth tests
        print("\n🔐 Authentication Tests:")
        # Test registration first (bug fix verification)
        self.test_register()
        
        if not self.test_login():
            print("\n⚠️  Login failed - skipping authenticated tests")
            return False
        
        # Authenticated tests
        print("\n👤 User Tests:")
        self.test_get_subscription()
        self.test_get_conversations()
        
        # Conversation tests
        print("\n💬 Conversation Tests:")
        self.test_create_conversation()
        
        # Chat tests with different solution types
        print("\n🤖 AI Solution Tests:")
        self.test_chat_send_code_solution()
        self.test_chat_send_marketing_solution()
        
        # Summary
        print("\n" + "="*60)
        print(f"📊 RESULTS: {self.tests_passed}/{self.tests_run} tests passed")
        print("="*60 + "\n")
        
        return self.tests_passed == self.tests_run

def main():
    tester = NiveAITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
