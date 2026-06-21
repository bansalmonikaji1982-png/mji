import requests
import sys
import time
from datetime import datetime

class NiveAITester:
    def __init__(self, base_url="https://nive-ultra.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.user_id = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_results = []

    def log_test(self, name, passed, message=""):
        """Log test result"""
        self.tests_run += 1
        if passed:
            self.tests_passed += 1
            print(f"✅ {name}: PASSED")
        else:
            print(f"❌ {name}: FAILED - {message}")
        self.test_results.append({
            "name": name,
            "passed": passed,
            "message": message
        })

    def test_health_check(self):
        """Test health check endpoint"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=10)
            passed = response.status_code == 200
            self.log_test("Health Check", passed, f"Status: {response.status_code}")
            return passed
        except Exception as e:
            self.log_test("Health Check", False, str(e))
            return False

    def test_register(self):
        """Test user registration"""
        try:
            timestamp = int(time.time())
            email = f"test_{timestamp}@niveai.com"
            password = "TestPass123!"
            
            response = requests.post(
                f"{self.base_url}/auth/register",
                json={"email": email, "password": password, "name": "Test User"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.token = data['access_token']
                    self.user_id = data['user']['id']
                    self.log_test("User Registration", True, f"User created: {email}")
                    return True
                else:
                    self.log_test("User Registration", False, "Missing token or user in response")
                    return False
            else:
                self.log_test("User Registration", False, f"Status: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            self.log_test("User Registration", False, str(e))
            return False

    def test_login(self):
        """Test user login with demo credentials"""
        try:
            response = requests.post(
                f"{self.base_url}/auth/login",
                json={"email": "demo@niveai.com", "password": "demo123"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'access_token' in data and 'user' in data:
                    self.token = data['access_token']
                    self.user_id = data['user']['id']
                    self.log_test("User Login", True, f"Logged in as: {data['user']['email']}")
                    return True
                else:
                    self.log_test("User Login", False, "Missing token or user in response")
                    return False
            else:
                self.log_test("User Login", False, f"Status: {response.status_code}, {response.text}")
                return False
        except Exception as e:
            self.log_test("User Login", False, str(e))
            return False

    def test_get_me(self):
        """Test get current user endpoint"""
        try:
            response = requests.get(
                f"{self.base_url}/auth/me",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'id' in data and 'email' in data:
                    self.log_test("Get Current User", True, f"User: {data['email']}")
                    return True
                else:
                    self.log_test("Get Current User", False, "Missing user data")
                    return False
            else:
                self.log_test("Get Current User", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Current User", False, str(e))
            return False

    def test_get_models(self):
        """Test get models endpoint"""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'models' in data:
                    models = data['models']
                    expected_models = ['ultra', 'pro', 'balanced', 'compact', 'fast']
                    model_keys = [m['key'] for m in models]
                    
                    if len(models) == 5 and all(key in model_keys for key in expected_models):
                        self.log_test("Get Models", True, f"Found {len(models)} models: {model_keys}")
                        return True
                    else:
                        self.log_test("Get Models", False, f"Expected 5 models, got {len(models)}: {model_keys}")
                        return False
                else:
                    self.log_test("Get Models", False, "Missing 'models' in response")
                    return False
            else:
                self.log_test("Get Models", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Models", False, str(e))
            return False

    def test_create_conversation(self):
        """Test create conversation"""
        try:
            response = requests.post(
                f"{self.base_url}/conversations",
                json={"title": "Test Conversation"},
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'id' in data and 'title' in data:
                    self.conversation_id = data['id']
                    self.log_test("Create Conversation", True, f"Created: {data['title']}")
                    return True
                else:
                    self.log_test("Create Conversation", False, "Missing conversation data")
                    return False
            else:
                self.log_test("Create Conversation", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Create Conversation", False, str(e))
            return False

    def test_get_conversations(self):
        """Test get conversations list"""
        try:
            response = requests.get(
                f"{self.base_url}/conversations",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if isinstance(data, list):
                    self.log_test("Get Conversations", True, f"Found {len(data)} conversations")
                    return True
                else:
                    self.log_test("Get Conversations", False, "Response is not a list")
                    return False
            else:
                self.log_test("Get Conversations", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Conversations", False, str(e))
            return False

    def test_send_message(self):
        """Test sending a chat message"""
        try:
            # Note: This is a streaming endpoint, we'll just check if it starts streaming
            response = requests.post(
                f"{self.base_url}/chat/send",
                json={
                    "conversation_id": None,
                    "model_key": "compact",
                    "message": "Hello, this is a test message. Please respond with 'Test successful'."
                },
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=30,
                stream=True
            )
            
            if response.status_code == 200:
                # Check if we get streaming response
                content_type = response.headers.get('content-type', '')
                if 'text/event-stream' in content_type:
                    # Read first few chunks to verify streaming works
                    chunks_received = 0
                    conversation_id = None
                    
                    for line in response.iter_lines(decode_unicode=True):
                        if line and line.startswith('data: '):
                            chunks_received += 1
                            data_str = line[6:]
                            if data_str != '[DONE]':
                                try:
                                    import json
                                    data = json.loads(data_str)
                                    if data.get('type') == 'meta':
                                        conversation_id = data.get('conversation_id')
                                except:
                                    pass
                        
                        # Stop after receiving some chunks
                        if chunks_received >= 5:
                            break
                    
                    if chunks_received > 0:
                        self.conversation_id = conversation_id
                        self.log_test("Send Message", True, f"Received {chunks_received} chunks, conversation_id: {conversation_id}")
                        return True
                    else:
                        self.log_test("Send Message", False, "No chunks received")
                        return False
                else:
                    self.log_test("Send Message", False, f"Wrong content type: {content_type}")
                    return False
            else:
                self.log_test("Send Message", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Send Message", False, str(e))
            return False

    def test_get_conversation_messages(self):
        """Test getting conversation with messages"""
        if not hasattr(self, 'conversation_id') or not self.conversation_id:
            self.log_test("Get Conversation Messages", False, "No conversation_id available")
            return False
        
        try:
            # Wait a bit for message to be saved
            time.sleep(2)
            
            response = requests.get(
                f"{self.base_url}/conversations/{self.conversation_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'conversation' in data and 'messages' in data:
                    messages = data['messages']
                    self.log_test("Get Conversation Messages", True, f"Found {len(messages)} messages")
                    return True
                else:
                    self.log_test("Get Conversation Messages", False, "Missing conversation or messages")
                    return False
            else:
                self.log_test("Get Conversation Messages", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Conversation Messages", False, str(e))
            return False

    def test_delete_conversation(self):
        """Test deleting a conversation"""
        if not hasattr(self, 'conversation_id') or not self.conversation_id:
            self.log_test("Delete Conversation", False, "No conversation_id available")
            return False
        
        try:
            response = requests.delete(
                f"{self.base_url}/conversations/{self.conversation_id}",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.log_test("Delete Conversation", True, "Conversation deleted")
                    return True
                else:
                    self.log_test("Delete Conversation", False, "Success flag not true")
                    return False
            else:
                self.log_test("Delete Conversation", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Delete Conversation", False, str(e))
            return False

    def test_get_pricing_plans(self):
        """Test get pricing plans endpoint"""
        try:
            response = requests.get(f"{self.base_url}/pricing/plans", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if 'plans' in data and 'credit_packs' in data:
                    plans = data['plans']
                    credit_packs = data['credit_packs']
                    
                    # Check for 4 subscription plans
                    expected_plans = ['free', 'starter', 'pro', 'unlimited']
                    plan_ids = [p['id'] for p in plans]
                    
                    # Check for 3 credit packs
                    expected_packs = ['small', 'medium', 'large']
                    pack_ids = [p['id'] for p in credit_packs]
                    
                    # Verify INR prices
                    plan_prices = {p['id']: p['price_display'] for p in plans}
                    pack_prices = {p['id']: p['price_display'] for p in credit_packs}
                    
                    if (len(plans) == 4 and all(pid in plan_ids for pid in expected_plans) and
                        len(credit_packs) == 3 and all(pid in pack_ids for pid in expected_packs)):
                        self.log_test("Get Pricing Plans", True, 
                                    f"Found 4 plans: {plan_prices}, 3 packs: {pack_prices}")
                        return True
                    else:
                        self.log_test("Get Pricing Plans", False, 
                                    f"Expected 4 plans and 3 packs, got {len(plans)} plans and {len(credit_packs)} packs")
                        return False
                else:
                    self.log_test("Get Pricing Plans", False, "Missing 'plans' or 'credit_packs' in response")
                    return False
            else:
                self.log_test("Get Pricing Plans", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get Pricing Plans", False, str(e))
            return False

    def test_get_user_subscription(self):
        """Test get user subscription endpoint"""
        try:
            response = requests.get(
                f"{self.base_url}/user/subscription",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if 'credits' in data and 'plan' in data:
                    credits = data['credits']
                    plan = data['plan']
                    self.log_test("Get User Subscription", True, 
                                f"Plan: {plan}, Credits: {credits}")
                    return True
                else:
                    self.log_test("Get User Subscription", False, "Missing 'credits' or 'plan' in response")
                    return False
            else:
                self.log_test("Get User Subscription", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Get User Subscription", False, str(e))
            return False

    def test_activate_free_plan(self):
        """Test activate free plan endpoint"""
        try:
            response = requests.post(
                f"{self.base_url}/payment/activate-free",
                headers={"Authorization": f"Bearer {self.token}"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    self.log_test("Activate Free Plan", True, 
                                f"Free plan activated, credits: {data.get('credits', 'N/A')}")
                    return True
                else:
                    self.log_test("Activate Free Plan", False, "Success flag not true")
                    return False
            else:
                self.log_test("Activate Free Plan", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("Activate Free Plan", False, str(e))
            return False

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*60)
        print(f"📊 TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%")
        print("="*60)
        
        if self.tests_passed < self.tests_run:
            print("\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['passed']:
                    print(f"  - {result['name']}: {result['message']}")
        
        return self.tests_passed == self.tests_run

def main():
    print("🚀 Starting Nive AI Backend Tests")
    print("="*60)
    
    tester = NiveAITester()
    
    # Run tests in sequence
    tests = [
        ("Health Check", tester.test_health_check),
        ("User Login", tester.test_login),
        ("Get Current User", tester.test_get_me),
        ("Get Models", tester.test_get_models),
        ("Get Pricing Plans", tester.test_get_pricing_plans),
        ("Get User Subscription", tester.test_get_user_subscription),
        ("Activate Free Plan", tester.test_activate_free_plan),
        ("Get Conversations", tester.test_get_conversations),
        ("Send Message", tester.test_send_message),
        ("Get Conversation Messages", tester.test_get_conversation_messages),
        ("Delete Conversation", tester.test_delete_conversation),
    ]
    
    for test_name, test_func in tests:
        try:
            test_func()
        except Exception as e:
            print(f"❌ {test_name}: EXCEPTION - {str(e)}")
        print()
    
    # Print summary
    success = tester.print_summary()
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
