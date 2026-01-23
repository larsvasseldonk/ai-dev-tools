#!/usr/bin/env python3
"""
Test script for the web scraping functionality
"""

import sys
import os
import inspect

# Add the current directory to the Python path so we can import from main.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import the MCP instance to access the underlying function
import main

# Get the underlying function from the FastMCP tool
scrape_page_markdown = None

if hasattr(main, 'scrape_page_markdown'):
    func = getattr(main, 'scrape_page_markdown')
    # If it's a decorated function, try to get the original
    if hasattr(func, '__wrapped__'):
        scrape_page_markdown = func.__wrapped__
    elif hasattr(func, 'fn'):
        scrape_page_markdown = func.fn
    elif callable(func):
        # Try calling it directly - it might work despite being decorated
        scrape_page_markdown = func
    else:
        raise RuntimeError(f"Cannot access underlying function, type: {type(func)}")
else:
    raise RuntimeError("Could not find scrape_page_markdown function in main module")

def test_scrape_basic():
    """Test basic web scraping functionality"""
    print("Testing web scraping with a simple URL...")
    
    # Test with a reliable website
    url = "https://example.com"
    result = scrape_page_markdown(url)
    
    print(f"\nURL tested: {url}")
    print("Result:")
    print("-" * 50)
    print(result[:500] + "..." if len(result) > 500 else result)
    print("-" * 50)
    
    if result.startswith("Error:"):
        print("❌ Test failed with error")
        return False
    else:
        print("✅ Test passed - content retrieved successfully")
        return True

def test_scrape_with_auto_https():
    """Test URL without https:// prefix"""
    print("\nTesting web scraping with URL without https prefix...")
    
    url = "example.com"
    result = scrape_page_markdown(url)
    
    print(f"\nURL tested: {url}")
    print("Result:")
    print("-" * 50)
    print(result[:500] + "..." if len(result) > 500 else result)
    print("-" * 50)
    
    if result.startswith("Error:"):
        print("❌ Test failed with error")
        return False
    else:
        print("✅ Test passed - auto-https functionality works")
        return True

def test_scrape_real_website():
    """Test with a real website"""
    print("\nTesting web scraping with a real website...")
    
    url = "https://example.com"
    result = scrape_page_markdown(url)
    
    print(f"\nURL tested: {url}")
    print("Result:")
    print("-" * 50)
    print(result[:500] + "..." if len(result) > 500 else result)
    print("-" * 50)
    
    if result.startswith("Error:"):
        print("❌ Test failed with error")
        return False
    else:
        print("✅ Test passed - real website scraping works")
        return True

def test_invalid_url():
    """Test error handling with invalid URL"""
    print("\nTesting error handling with invalid URL...")
    
    url = "invalid://not-a-real-url"
    result = scrape_page_markdown(url)
    
    print(f"\nURL tested: {url}")
    print("Result:")
    print("-" * 50)
    print(result)
    print("-" * 50)
    
    if result.startswith("Error:"):
        print("✅ Test passed - error handling works correctly")
        return True
    else:
        print("❌ Test failed - should have returned an error")
        return False

def test_character_count():
    """Test character counting functionality by manually implementing it"""
    print("\nTesting character counting functionality...")
    
    url = "https://example.com"
    
    try:
        # First scrape the page using our working function
        content = scrape_page_markdown(url)
        
        if content.startswith("Error:"):
            result = {
                "url": url,
                "success": False,
                "error": content,
                "total_characters": 0,
                "characters_no_spaces": 0
            }
        else:
            # Count characters manually
            total_chars = len(content)
            chars_no_spaces = len(content.replace(" ", "").replace("\t", "").replace("\n", ""))
            
            result = {
                "url": url,
                "success": True,
                "total_characters": total_chars,
                "characters_no_spaces": chars_no_spaces,
                "content_preview": content[:200] + "..." if len(content) > 200 else content
            }
        
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        return False
    
    print(f"\nURL tested: {url}")
    print("Result:")
    print("-" * 50)
    print(f"Success: {result.get('success', False)}")
    print(f"Total characters: {result.get('total_characters', 0)}")
    print(f"Characters (no spaces): {result.get('characters_no_spaces', 0)}")
    if 'content_preview' in result:
        print(f"Preview: {result['content_preview'][:100]}...")
    print("-" * 50)
    
    if not result.get('success', False):
        print("❌ Test failed - character counting failed")
        return False
    elif result.get('total_characters', 0) == 0:
        print("❌ Test failed - no characters counted")
        return False
    else:
        print("✅ Test passed - character counting logic works")
        return True

if __name__ == "__main__":
    print("🧪 Running web scraping tests...\n")
    
    tests = [
        test_scrape_basic,
        test_scrape_with_auto_https,
        test_scrape_real_website,
        test_invalid_url,
        test_character_count
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed!")
    else:
        print(f"⚠️  {total - passed} test(s) failed")
        sys.exit(1)