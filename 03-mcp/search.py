#!/usr/bin/env python3
"""
FastMCP Documentation Search System using minsearch

This module:
1. Extracts .md and .mdx files from the FastMCP zip file
2. Removes the first part of the path (fastmcp-main/) from filenames
3. Indexes the files using minsearch
4. Provides a search function to retrieve the 5 most relevant documents
"""

import zipfile
import os
from pathlib import Path
from typing import List, Dict, Any
from minsearch import Index


class FastMCPDocSearch:
    """FastMCP documentation search system using minsearch"""
    
    def __init__(self, zip_path: str = "fastmcp-main.zip"):
        self.zip_path = zip_path
        self.index = None
        self.documents = []
        
    def extract_md_files(self) -> List[Dict[str, str]]:
        """Extract all .md and .mdx files from the zip file"""
        documents = []
        
        print(f"📁 Extracting MD/MDX files from {self.zip_path}...")
        
        try:
            with zipfile.ZipFile(self.zip_path, 'r') as zip_file:
                for file_info in zip_file.filelist:
                    # Check if file is .md or .mdx
                    if file_info.filename.endswith(('.md', '.mdx')):
                        # Skip directories
                        if file_info.filename.endswith('/'):
                            continue
                            
                        try:
                            # Read file content
                            with zip_file.open(file_info.filename) as file:
                                content = file.read().decode('utf-8', errors='ignore')
                            
                            # Remove the first part of the path (fastmcp-main/)
                            clean_filename = file_info.filename
                            if clean_filename.startswith('fastmcp-main/'):
                                clean_filename = clean_filename[len('fastmcp-main/'):]
                            
                            # Create document
                            document = {
                                'filename': clean_filename,
                                'content': content,
                                'size': len(content)
                            }
                            
                            documents.append(document)
                            print(f"  ✓ Extracted: {clean_filename} ({len(content)} chars)")
                            
                        except Exception as e:
                            print(f"  ⚠️ Error reading {file_info.filename}: {e}")
                            continue
                            
        except FileNotFoundError:
            print(f"❌ Zip file not found: {self.zip_path}")
            return []
        except Exception as e:
            print(f"❌ Error processing zip file: {e}")
            return []
        
        print(f"📚 Successfully extracted {len(documents)} documents")
        return documents
    
    def build_index(self):
        """Build the minsearch index from extracted documents"""
        print("🔍 Building search index...")
        
        # Extract documents if not already done
        if not self.documents:
            self.documents = self.extract_md_files()
        
        if not self.documents:
            print("❌ No documents to index")
            return False
        
        # Create the index with text fields for content and filename
        # filename is also a text field so we can search in filenames
        self.index = Index(
            text_fields=["content", "filename"],
            keyword_fields=[]  # No exact keyword matching needed for this use case
        )
        
        # Fit the index with documents
        self.index.fit(self.documents)
        
        print(f"✅ Index built with {len(self.documents)} documents")
        return True
    
    def search(self, query: str, num_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search for documents relevant to the query
        
        Args:
            query: Search query string
            num_results: Number of results to return (default: 5)
            
        Returns:
            List of relevant documents with scores
        """
        if not self.index:
            print("❌ Index not built. Call build_index() first.")
            return []
        
        # Search with boosting - give more weight to filename matches
        boost_dict = {
            "filename": 2.0,  # Filename matches are more important
            "content": 1.0    # Normal weight for content matches
        }
        
        results = self.index.search(
            query=query,
            boost_dict=boost_dict,
            num_results=num_results
        )
        
        return results
    
    def print_search_results(self, query: str, results: List[Dict[str, Any]]):
        """Pretty print search results"""
        print(f"\n🔍 Search results for: '{query}'")
        print("=" * 60)
        
        if not results:
            print("No results found.")
            return
        
        for i, doc in enumerate(results, 1):
            print(f"\n{i}. 📄 {doc['filename']}")
            score = doc.get('score', 'N/A')
            if isinstance(score, (int, float)):
                print(f"   Score: {score:.3f}")
            else:
                print(f"   Score: {score}")
            print(f"   Size: {doc.get('size', 0)} characters")
            
            # Show content preview
            content = doc.get('content', '')
            preview = content[:200].replace('\n', ' ').strip()
            if len(content) > 200:
                preview += "..."
            print(f"   Preview: {preview}")
            print("-" * 40)


def main():
    """Test the search system"""
    # Initialize the search system
    search_system = FastMCPDocSearch()
    
    # Build the index
    if not search_system.build_index():
        print("Failed to build index")
        return
    
    # Test searches
    test_queries = [
        "getting started",
        "installation",
        "tools",
        "configuration",
        "examples"
    ]
    
    print("\n" + "=" * 80)
    print("🧪 TESTING SEARCH FUNCTIONALITY")
    print("=" * 80)
    
    for query in test_queries:
        results = search_system.search(query, num_results=3)  # Show top 3 for testing
        search_system.print_search_results(query, results)
        print()
    
    # Interactive search
    print("\n" + "=" * 80)
    print("💬 INTERACTIVE SEARCH")
    print("=" * 80)
    print("Enter search queries (type 'quit' to exit):")
    
    while True:
        try:
            user_query = input("\n🔍 Search: ").strip()
            if user_query.lower() in ['quit', 'exit', 'q']:
                break
            
            if user_query:
                results = search_system.search(user_query)
                search_system.print_search_results(user_query, results)
                
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()