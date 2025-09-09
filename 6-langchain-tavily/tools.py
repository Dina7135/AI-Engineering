import json
import os
from datetime import datetime
from typing import List, Optional

from langchain.tools import BaseTool
from pydantic import BaseModel, Field

from schemas import JournalEntry, Source


class ResearchJournalInput(BaseModel):
    """Input schema for research journal operations"""
    action: str = Field(description="Action to perform: 'save', 'read', or 'search'")
    topic: str = Field(description="Research topic", default="")
    content: str = Field(description="Content to save", default="")
    search_query: str = Field(description="Query to search in journal", default="")
    sources: List[Source] = Field(description="Sources for the research", default_factory=list)


class ResearchJournalTool(BaseTool):
    """Tool for managing a persistent research journal"""
    
    name: str = "research_journal"
    description: str = """
    Manage research journal entries. Use this tool to:
    - save: Save research findings to journal (requires action, topic, and content parameters)
    - read: Read recent journal entries (requires only action parameter)
    - search: Search journal for specific topics (requires action and search_query parameters)
    
    Parameters:
    - action: Must be "save", "read", or "search"
    - topic: Topic name (required for save)
    - content: Research content (required for save)  
    - search_query: Search terms (required for search)
    
    Examples:
    - Save: action="save", topic="AI Healthcare", content="AI improves diagnosis accuracy"
    - Read: action="read"
    - Search: action="search", search_query="healthcare"
    """
    
    args_schema: type[BaseModel] = ResearchJournalInput
    journal_file: str = "research_journal.json"
    
    def _run(self, action: str, topic: str = "", content: str = "", search_query: str = "", sources: List[Source] = None) -> str:
        """Execute journal operations"""
        
        if action == "save":
            if not topic or not content:
                return "Error: Both topic and content are required for saving"
            return self._save_entry(topic, content, sources or [])
        elif action == "read":
            return self._read_entries()
        elif action == "search":
            if not search_query:
                return "Error: Search query is required for searching"
            return self._search_entries(search_query)
        else:
            return f"Unknown action: {action}. Use 'save', 'read', or 'search'"
    
    def _save_entry(self, topic: str, content: str, sources: List[Source] = None, tags: List[str] = None) -> str:
        """Save a new research entry with sources and tags"""
        if not topic or not content:
            return "Error: Both topic and content are required for saving"
        
        # Load existing entries
        entries = self._load_journal()
        
        # Auto-generate tags if not provided
        if tags is None:
            tags = self._generate_tags(topic, content)
        
        # Use provided sources or empty list
        if sources is None:
            sources = []
        
        # Create new entry
        new_entry = JournalEntry(
            topic=topic,
            content=content,
            sources=sources,
            tags=tags,
            timestamp=datetime.now().isoformat()
        )
        
        entries.append(new_entry.dict())
        
        # Save back to file
        self._save_journal(entries)
        
        return f"✅ Saved research entry for topic: '{topic}' with {len(sources)} sources and {len(tags)} tags at {new_entry.timestamp}"
    
    def _generate_tags(self, topic: str, content: str) -> List[str]:
        """Auto-generate tags based on topic and content"""
        tags = []
        
        # Add topic-based tags
        topic_words = topic.lower().split()
        for word in topic_words:
            if len(word) > 3:  # Skip short words
                tags.append(word)
        
        # Add content-based tags (look for key terms)
        content_lower = content.lower()
        key_terms = [
            "artificial intelligence", "ai", "machine learning", "healthcare", 
            "diagnosis", "treatment", "medical", "clinical", "patient",
            "technology", "research", "study", "analysis", "data"
        ]
        
        for term in key_terms:
            if term in content_lower and term not in tags:
                tags.append(term.replace(" ", "_"))
        
        return tags[:5]  # Limit to 5 tags
    
    def _read_entries(self, limit: int = 5) -> str:
        """Read recent journal entries"""
        entries = self._load_journal()
        
        if not entries:
            return "📖 Research journal is empty. Start by saving some research findings!"
        
        # Get recent entries
        recent_entries = entries[-limit:] if len(entries) > limit else entries
        
        result = f"📚 Recent Research Journal Entries (showing {len(recent_entries)} of {len(entries)}):\n\n"
        
        for i, entry in enumerate(recent_entries, 1):
            timestamp = entry.get('timestamp', 'Unknown time')
            topic = entry.get('topic', 'Unknown topic')
            content = entry.get('content', '')
            
            # Truncate long content
            display_content = content[:200] + "..." if len(content) > 200 else content
            
            result += f"{i}. 📝 {topic} ({timestamp[:10]})\n"
            result += f"   {display_content}\n\n"
        
        return result
    
    def _search_entries(self, query: str) -> str:
        """Search journal entries for specific content"""
        if not query:
            return "Error: Search query is required"
        
        entries = self._load_journal()
        
        if not entries:
            return "📖 Research journal is empty. No entries to search."
        
        # Simple text search in topic and content
        matching_entries = []
        query_lower = query.lower()
        
        for entry in entries:
            topic = entry.get('topic', '').lower()
            content = entry.get('content', '').lower()
            
            if query_lower in topic or query_lower in content:
                matching_entries.append(entry)
        
        if not matching_entries:
            return f"🔍 No entries found matching '{query}'"
        
        result = f"🔍 Found {len(matching_entries)} entries matching '{query}':\n\n"
        
        for i, entry in enumerate(matching_entries, 1):
            timestamp = entry.get('timestamp', 'Unknown time')
            topic = entry.get('topic', 'Unknown topic')
            content = entry.get('content', '')
            
            # Truncate long content
            display_content = content[:150] + "..." if len(content) > 150 else content
            
            result += f"{i}. 📝 {topic} ({timestamp[:10]})\n"
            result += f"   {display_content}\n\n"
        
        return result
    
    def _load_journal(self) -> List[dict]:
        """Load journal entries from file"""
        if not os.path.exists(self.journal_file):
            return []
        
        try:
            with open(self.journal_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []
    
    def _save_journal(self, entries: List[dict]) -> None:
        """Save journal entries to file"""
        with open(self.journal_file, 'w', encoding='utf-8') as f:
            json.dump(entries, f, indent=2, ensure_ascii=False)
    
    def read_journal(self) -> str:
        """Public method to read journal contents"""
        return self._read_entries(limit=10)