"""
POC Script for Nive AI - Testing HuggingFace Proxy API
Tests: API connectivity, model switching, response format, streaming, reasoning content
"""

import requests
import json
import time

# API Configuration
API_BASE_URL = "https://4idn-my-lovable-api.hf.space"
CHAT_ENDPOINT = f"{API_BASE_URL}/v1/chat/completions"

# Model configurations to test - will probe to find working ones
POTENTIAL_MODELS = [
    # Nemotron Ultra variants
    "nvidia/nemotron-ultra-253b-v1",
    "nvidia/llama-3.1-nemotron-ultra-253b-v1-thinker",
    "nemotron-ultra-253b",
    "nemotron-ultra",
    
    # Nemotron 340B variants
    "nvidia/nemotron-4-340b-instruct",
    "nemotron-340b-instruct",
    "nemotron-340b",
    
    # Llama 3.2 3B variants
    "meta/llama-3.2-3b-instruct",
    "meta-llama/Llama-3.2-3B-Instruct",
    "llama-3.2-3b",
    
    # Other Nemotron variants
    "nvidia/llama-3.1-nemotron-70b-instruct",
    "nvidia/nemotron-mini-4b-instruct",
    
    # Default/no model specified
    None
]

def test_api_health():
    """Test if the API is healthy"""
    print("\n" + "="*60)
    print("TEST 1: API Health Check")
    print("="*60)
    
    try:
        response = requests.get(API_BASE_URL, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_basic_chat(model=None):
    """Test basic chat completion"""
    print(f"\n{'='*60}")
    print(f"TEST: Basic Chat (model={model})")
    print("="*60)
    
    payload = {
        "messages": [
            {"role": "user", "content": "Say hello in exactly 5 words."}
        ]
    }
    
    if model:
        payload["model"] = model
    
    print(f"Request payload: {json.dumps(payload, indent=2)}")
    
    try:
        start_time = time.time()
        response = requests.post(
            CHAT_ENDPOINT,
            json=payload,
            timeout=120,
            headers={"Content-Type": "application/json"}
        )
        elapsed = time.time() - start_time
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Time: {elapsed:.2f}s")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ SUCCESS! Full response:")
            print(json.dumps(data, indent=2, default=str))
            
            # Extract key fields
            if "choices" in data and len(data["choices"]) > 0:
                choice = data["choices"][0]
                message = choice.get("message", {})
                print(f"\n📝 Content: {message.get('content', 'N/A')}")
                
                # Check for reasoning content
                reasoning = message.get("reasoning_content") or data.get("reasoning_content")
                if reasoning:
                    print(f"🧠 Reasoning: {reasoning[:200]}...")
                    
            return True, data
        else:
            print(f"❌ Error response: {response.text}")
            return False, None
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (120s)")
        return False, None
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return False, None

def test_with_optional_params(model=None):
    """Test with optional OpenAI-compatible parameters"""
    print(f"\n{'='*60}")
    print(f"TEST: Chat with optional params (model={model})")
    print("="*60)
    
    payload = {
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "What is 2+2? Answer briefly."}
        ],
        "temperature": 0.7,
        "max_tokens": 100
    }
    
    if model:
        payload["model"] = model
    
    print(f"Request payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            CHAT_ENDPOINT,
            json=payload,
            timeout=120,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS with optional params!")
            if "choices" in data:
                content = data["choices"][0].get("message", {}).get("content", "")
                print(f"📝 Response: {content}")
            return True, data
        else:
            print(f"❌ Error: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False, None

def test_streaming(model=None):
    """Test streaming responses"""
    print(f"\n{'='*60}")
    print(f"TEST: Streaming (model={model})")
    print("="*60)
    
    payload = {
        "messages": [
            {"role": "user", "content": "Count from 1 to 5."}
        ],
        "stream": True
    }
    
    if model:
        payload["model"] = model
    
    print(f"Request payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(
            CHAT_ENDPOINT,
            json=payload,
            timeout=120,
            headers={"Content-Type": "application/json"},
            stream=True
        )
        
        print(f"\nStatus Code: {response.status_code}")
        print(f"Content-Type: {response.headers.get('content-type', 'N/A')}")
        
        if response.status_code == 200:
            content_type = response.headers.get('content-type', '')
            
            if 'text/event-stream' in content_type or 'stream' in content_type:
                print("✅ Streaming supported! Reading chunks...")
                full_content = ""
                chunk_count = 0
                
                for line in response.iter_lines():
                    if line:
                        line_str = line.decode('utf-8')
                        if line_str.startswith('data: '):
                            data_str = line_str[6:]
                            if data_str != '[DONE]':
                                try:
                                    chunk = json.loads(data_str)
                                    if "choices" in chunk:
                                        delta = chunk["choices"][0].get("delta", {})
                                        content = delta.get("content", "")
                                        if content:
                                            full_content += content
                                            chunk_count += 1
                                except json.JSONDecodeError:
                                    pass
                    if chunk_count > 10:  # Limit for testing
                        break
                        
                print(f"📝 Streamed content: {full_content}")
                print(f"Chunks received: {chunk_count}")
                return True, {"streaming": True, "content": full_content}
            else:
                # Non-streaming response
                data = response.json()
                print("⚠️ Server returned non-streaming response")
                print(json.dumps(data, indent=2, default=str))
                return True, {"streaming": False, "data": data}
        else:
            print(f"❌ Error: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False, None

def test_reasoning_query(model=None):
    """Test with a reasoning-heavy query to check for reasoning_content"""
    print(f"\n{'='*60}")
    print(f"TEST: Reasoning Query (model={model})")
    print("="*60)
    
    payload = {
        "messages": [
            {"role": "user", "content": "Think step by step: If I have 3 apples and give away 1, then buy 5 more, how many do I have?"}
        ]
    }
    
    if model:
        payload["model"] = model
    
    try:
        response = requests.post(
            CHAT_ENDPOINT,
            json=payload,
            timeout=120,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ SUCCESS!")
            
            # Check various places for reasoning content
            reasoning_found = False
            if "choices" in data and len(data["choices"]) > 0:
                choice = data["choices"][0]
                message = choice.get("message", {})
                
                # Check message.reasoning_content
                if message.get("reasoning_content"):
                    print(f"🧠 message.reasoning_content: {message['reasoning_content'][:300]}...")
                    reasoning_found = True
                
                # Check choice.reasoning_content
                if choice.get("reasoning_content"):
                    print(f"🧠 choice.reasoning_content: {choice['reasoning_content'][:300]}...")
                    reasoning_found = True
                    
                content = message.get("content", "")
                print(f"📝 Content: {content[:500]}")
                
            # Check top-level reasoning_content
            if data.get("reasoning_content"):
                print(f"🧠 top-level reasoning_content: {data['reasoning_content'][:300]}...")
                reasoning_found = True
                
            if not reasoning_found:
                print("ℹ️ No separate reasoning_content field found")
                
            return True, data
        else:
            print(f"❌ Error: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ Failed: {e}")
        return False, None

def find_working_models():
    """Probe to find which models work"""
    print("\n" + "="*60)
    print("PROBING: Finding working models")
    print("="*60)
    
    working_models = []
    
    for model in POTENTIAL_MODELS:
        print(f"\n--- Testing model: {model} ---")
        success, data = test_basic_chat(model)
        if success:
            working_models.append({
                "model_id": model,
                "response": data
            })
            # Extract actual model name from response if available
            if data and "model" in data:
                print(f"   Server reported model: {data['model']}")
                
    return working_models

def main():
    """Run all POC tests"""
    print("\n" + "#"*60)
    print("# NIVE AI - POC Testing Script")
    print("#"*60)
    
    # Test 1: Health check
    if not test_api_health():
        print("\n❌ API is not healthy. Stopping tests.")
        return
    
    # Test 2: Basic chat without model
    success, data = test_basic_chat(None)
    working_model = None
    
    if success:
        print("\n✅ Basic chat works without specifying model!")
        
        # Test 3: With optional parameters
        test_with_optional_params(None)
        
        # Test 4: Streaming
        test_streaming(None)
        
        # Test 5: Reasoning query
        test_reasoning_query(None)
    else:
        print("\n⚠️ Basic chat failed, trying to find working models...")
        working = find_working_models()
        if working:
            working_model = working[0]["model_id"]
            print(f"\n✅ Found working model: {working_model}")
    
    # Final summary
    print("\n" + "#"*60)
    print("# POC SUMMARY")
    print("#"*60)
    print("""
Based on testing:
1. API Base URL: https://4idn-my-lovable-api.hf.space
2. Endpoint: POST /v1/chat/completions
3. Request format: {"messages": [{"role": "...", "content": "..."}]}
4. Optional fields: model, temperature, max_tokens, stream

For the app, we'll implement:
- Model selection (the API may have default/multiple models)
- Streaming if supported
- Reasoning content extraction if available
""")

if __name__ == "__main__":
    main()
