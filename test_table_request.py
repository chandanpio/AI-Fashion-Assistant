#!/usr/bin/env python3
"""Test the new structured JSON output with table view request."""

import requests
import json
from typing import Generator

def stream_chat(query: str, user_id: str = "test_user") -> Generator[dict, None, None]:
    """Stream chat response and parse SSE events."""
    url = "http://localhost:8000/chat/stream"
    
    print(f"\n{'='*80}")
    print(f"📨 Query: {query}")
    print(f"{'='*80}\n")
    
    try:
        with requests.post(url, json={"user_id": user_id, "question": query}, stream=True, timeout=60) as response:
            response.raise_for_status()
            
            for line in response.iter_lines():
                if not line:
                    continue
                
                line = line.decode() if isinstance(line, bytes) else line
                
                # Parse SSE format
                if line.startswith("event: "):
                    event_type = line[7:].strip()
                    continue
                
                if line.startswith("data: "):
                    data_str = line[6:].strip()
                    try:
                        data = json.loads(data_str)
                        yield {"event": event_type, "data": data}
                    except json.JSONDecodeError:
                        print(f"Failed to parse: {data_str[:100]}")
    
    except requests.exceptions.RequestException as e:
        print(f"❌ Request error: {e}")


def test_table_view_query():
    """Test query that explicitly requests table view."""
    query = "what is the difference between list and dictionary in python show me as a table view"
    
    components_found = False
    detected_intent = None
    
    for event in stream_chat(query):
        evt_type = event["event"]
        data = event["data"]
        
        if evt_type == "status":
            print(f"📍 {data.get('message')}")
        
        elif evt_type == "response":
            print(f"\n{'='*80}")
            print(f"📦 RESPONSE:")
            print(f"  Intent: {data.get('detected_intent')}")
            print(f"  Answer length: {len(data.get('answer', ''))} chars")
            print(f"  Components: {len(data.get('components', []))} items")
            
            if data.get('components'):
                components_found = True
                print(f"\n  Component Details:")
                for i, comp in enumerate(data.get('components', []), 1):
                    print(f"    [{i}] Type: {comp.get('type')}")
                    if comp.get('type') == 'table':
                        table_data = comp.get('data', {})
                        print(f"        Columns: {len(table_data.get('columns', []))}")
                        print(f"        Rows: {len(table_data.get('rows', []))}")
                    elif comp.get('type') == 'markdown':
                        print(f"        Text length: {len(comp.get('data', {}).get('text', ''))}")
            else:
                print(f"  ⚠️  NO COMPONENTS FOUND")
                print(f"  Answer preview: {data.get('answer', '')[:200]}...")
            
            detected_intent = data.get('detected_intent')
            print(f"{'='*80}\n")
        
        elif evt_type == "finalize":
            print(f"✅ Finalized - Confidence: {data.get('confidence')}")
    
    return components_found, detected_intent


if __name__ == "__main__":
    print("🚀 Testing Structured JSON Output with Table View Request\n")
    
    components_found, intent = test_table_view_query()
    
    print(f"\n{'='*80}")
    print(f"📊 TEST RESULTS:")
    print(f"  Detected Intent: {intent}")
    print(f"  Components Found: {'✅ YES' if components_found else '❌ NO'}")
    print(f"{'='*80}\n")
    
    if components_found:
        print("✅ SUCCESS: Components array is populated!")
    else:
        print("❌ FAILURE: Components array is empty")
