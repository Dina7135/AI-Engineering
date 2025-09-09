from typing import List
from datetime import datetime

from pydantic import BaseModel, Field


class Source(BaseModel):
    """Schema for a research source"""
    url: str = Field(description="The URL of the source")
    title: str = Field(description="Title of the source", default="")
    relevance_score: float = Field(description="How relevant this source is (0-1)", default=0.8)


class ResearchResponse(BaseModel):
    """Schema for research assistant response"""
    
    summary: str = Field(description="A clear, concise summary of the research findings")
    key_findings: List[str] = Field(
        description="List of 3-5 key findings or insights from the research",
        default_factory=list
    )
    sources: List[Source] = Field(
        description="List of sources used in the research",
        default_factory=list
    )
    research_gaps: List[str] = Field(
        description="Areas that need further research or investigation",
        default_factory=list
    )
    timestamp: str = Field(
        description="When this research was conducted",
        default_factory=lambda: datetime.now().isoformat()
    )


class JournalEntry(BaseModel):
    """Schema for research journal entries"""
    
    topic: str = Field(description="The research topic")
    content: str = Field(description="The research content and findings")
    sources: List[Source] = Field(description="Sources for this entry", default_factory=list)
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    tags: List[str] = Field(description="Tags for categorizing research", default_factory=list)


class AgentResponse(BaseModel):
    """Schema for agent response - same as ResearchResponse for compatibility"""
    
    summary: str = Field(description="A clear, concise summary of the research findings")
    key_findings: List[str] = Field(
        description="List of 3-5 key findings or insights from the research",
        default_factory=list
    )
    sources: List[Source] = Field(
        description="List of sources used in the research",
        default_factory=list
    )
    research_gaps: List[str] = Field(
        description="Areas that need further research or investigation",
        default_factory=list
    )
    timestamp: str = Field(
        description="When this research was conducted",
        default_factory=lambda: datetime.now().isoformat()
    )
