#!/usr/bin/env python3
"""
Interactive Research Assistant - Demonstrates autonomous query generation
"""

from dotenv import load_dotenv
load_dotenv()

from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langchain_core.output_parsers.pydantic import PydanticOutputParser
from langchain_core.output_parsers import BaseOutputParser
from langchain_core.runnables import chain, RunnableLambda
from langchain_core.prompts import PromptTemplate
from schemas import ResearchResponse
from tools import ResearchJournalTool
from typing import List


@chain
def parse_queries(ai_message) -> List[str]:
    """Parse LLM output into a clean list of queries"""
    text = ai_message.content
    queries = []
    for line in text.split('\n'):
        # Strip numbering, bullets, and whitespace
        clean_query = line.strip('1234567890. -•*').strip()
        if clean_query:
            queries.append(clean_query)
    return queries

class LookerAssistant:
    """A working research assistant that generates autonomous research strategies"""
    
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1)
        self.search_tool = TavilySearch(max_results=3)
        self.journal_tool = ResearchJournalTool()
        self.query_parser = parse_queries
        self.research_parser = PydanticOutputParser(pydantic_object=ResearchResponse)
    
    def research(self, topic: str) -> ResearchResponse:
        """Conduct autonomous research on a topic"""
        
        # Step 1: Generate search queries
        query_prompt = PromptTemplate(
            template="""
            Generate 3 effective search queries for researching "{topic}".
            Make them specific and varied. Return only the queries, one per line.
            """,
            input_variables=["topic"]
        )
        
        query_chain = query_prompt | self.llm | self.query_parser
        
        queries = query_chain.invoke({"topic": topic})
        
        # Step 2: Execute searches
        search_results = []
        for query in queries[:3]:
            try:
                result = self.search_tool.run(query)
                result_text = str(result) if isinstance(result, dict) else str(result)
                search_results.append(result_text)
            except Exception:
                search_results.append(f"Search failed for: {query}")
        
        # Step 3: Synthesize findings
        research_prompt = PromptTemplate(
            template="""
            Research Topic: {topic}
            
            Search Results:
            {results}
            
            Analyze these results and provide a comprehensive research summary.
            Focus on key insights, trends, and identify research gaps.
            
            {format_instructions}
            """,
            input_variables=["topic", "results"],
            partial_variables={"format_instructions": self.research_parser.get_format_instructions()}
        )
        
        # Combine and limit search results
        combined_results = "\n\n".join(search_results[:3])
        if len(combined_results) > 2000:
            combined_results = combined_results[:2000] + "..."
        
        research_chain = research_prompt | self.llm | self.research_parser
        
        research_result = research_chain.invoke({
            "topic": topic,
            "results": combined_results
        })
        
        # Step 4: Save to journal
        journal_content = f"Summary: {research_result.summary}\nKey Findings: {'; '.join(research_result.key_findings)}"
        sources = research_result.sources if research_result.sources else []
        self.journal_tool._run("save", topic, journal_content, sources=sources)
        
        return research_result
    
    def follow_up_research(self, original_topic: str) -> ResearchResponse:
        """Generate follow-up research based on previous findings"""
        
        # Check what we already know
        existing_research = self.journal_tool._run("search", search_query=original_topic)
        
        follow_up_prompt = PromptTemplate(
            template="""
            Based on existing research about "{original_topic}":
            {existing_research}...
            
            Generate 1 specific follow-up research query that would fill important gaps.
            """,
            input_variables=["original_topic", "existing_research"]
        )

        follow_up_query_parser = RunnableLambda(lambda response: response.content.strip())

        follow_up_chain = follow_up_prompt | self.llm | follow_up_query_parser
        follow_up_query = follow_up_chain.invoke({
            "original_topic": original_topic,
            "existing_research": existing_research
        })
        
        # Execute follow-up search
        try:
            search_result = self.search_tool.run(follow_up_query)
            result_text = str(search_result)
        except Exception:
            result_text = f"Follow-up search failed for: {follow_up_query}"
        
        # Synthesize follow-up findings
        follow_up_research_prompt = PromptTemplate(
            template="""
            Follow-up research on "{topic}":
            Query: {query}
            Results: {results}
            
            Provide insights from this follow-up research:
            {format_instructions}
            """,
            input_variables=["topic", "query", "results"],
            partial_variables={"format_instructions": self.research_parser.get_format_instructions()}
        )
        
        chain = follow_up_research_prompt | self.llm | self.research_parser
        result = chain.invoke({
            "topic": original_topic,
            "query": follow_up_query,
            "results": result_text[:1000]
        })
        
        # Save follow-up research
        journal_content = f"Follow-up Summary: {result.summary}\nFindings: {'; '.join(result.key_findings)}"
        self.journal_tool._run("save", f"{original_topic} - Follow-up", journal_content)
        
        return result

def looker_assistant_demo():
    """Interactive demo showing autonomous research capabilities"""
    assistant = LookerAssistant()
    
    print("🤖 Research Assistant")
    print("=" * 50)
    print("Just provide a topic - the agent will create its own research strategy!")
    print("Examples: 'Machine Learning', 'Climate Change', 'Blockchain Technology'")
    print("Type 'quit' to exit\n")
    
    while True:
        topic = input("🎯 Enter research topic: ").strip()
        
        if topic.lower() in ['quit', 'exit', 'q']:
            print("👋 Goodbye!")
            break
            
        if not topic:
            print("Please enter a topic!")
            continue
            
        print(f"\n🧠 Researching: {topic}")
        print("🔄 Agent is generating search queries and research plan...")
        print("-" * 50)
        
        try:
            # Autonomous research
            result = assistant.research(topic)
            
            print(f"\n📊 RESEARCH COMPLETED!")
            print(f"📝 Summary: {result.summary}")
            
            if result.key_findings:
                print(f"\n🔍 Key Findings ({len(result.key_findings)}):")
                for i, finding in enumerate(result.key_findings, 1):
                    print(f"  {i}. {finding}")
            
            if result.research_gaps:
                print(f"\n🔬 Research Gaps Identified:")
                for gap in result.research_gaps:
                    print(f"  • {gap}")
            
            # Ask if user wants follow-up research
            follow_up = input(f"\n🔄 Generate autonomous follow-up research for '{topic}'? (y/n): ").strip().lower()
            
            if follow_up in ['y', 'yes']:
                print("\n🧠 Generating follow-up research...")
                print("-" * 50)
                
                follow_result = assistant.follow_up_research(topic)
                
                print(f"\n📊 FOLLOW-UP RESEARCH COMPLETED!")
                print(f"📝 Summary: {follow_result.summary}")
                
                if follow_result.key_findings:
                    print(f"\n🔍 Additional Findings ({len(follow_result.key_findings)}):")
                    for i, finding in enumerate(follow_result.key_findings, 1):
                        print(f"  {i}. {finding}")
            
        except Exception as e:
            print(f"❌ Error during research: {e}")
        
        print("\n" + "=" * 50)

if __name__ == "__main__":
    looker_assistant_demo()