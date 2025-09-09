# Looker Assistant

An autonomous research assistant that demonstrates intelligent query generation and research synthesis using LangChain and AI agents.

## Overview

The Looker Assistant is an interactive research tool that autonomously generates research strategies, executes web searches, and synthesizes findings into comprehensive reports. It showcases how AI agents can independently create and execute research plans without requiring manual query crafting.

## Features

- **Autonomous Query Generation**: Automatically creates targeted search queries for any research topic
- **Multi-Source Research**: Executes multiple searches using Tavily Search API
- **Intelligent Synthesis**: Combines search results into structured research summaries
- **Research Journal**: Automatically saves findings with persistent storage
- **Follow-up Research**: Generates and executes follow-up queries based on initial findings
- **Interactive CLI**: User-friendly command-line interface for research sessions

## Architecture

The assistant follows a structured research workflow:

1. **Query Generation**: LLM generates 3 specific search queries for the topic
2. **Search Execution**: Runs searches using Tavily Search API
3. **Result Synthesis**: Analyzes and summarizes findings using structured output
4. **Journal Storage**: Saves research to persistent journal with metadata
5. **Follow-up Analysis**: Optionally generates targeted follow-up research

For a visual representation of the research flow, see [looker_assistant_flow.md](looker_assistant_flow.md).

## Core Components

### LookerAssistant Class

The main research orchestrator with key methods:

- `research(topic: str)`: Conducts autonomous research on any topic
- `follow_up_research(original_topic: str)`: Generates follow-up research based on existing findings

### Key Dependencies

- **LangChain OpenAI**: GPT-4o-mini for query generation and synthesis
- **Tavily Search**: Web search API for gathering research data
- **Pydantic**: Structured output parsing for research responses
- **Research Journal Tool**: Persistent storage for research findings

## Installation

1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables:
   ```bash
   cp .env.example .env
   # Add your OpenAI API key and Tavily API key
   ```

## Usage

### Interactive Mode

Run the assistant in interactive mode:

```bash
python looker_assistant.py
```

The assistant will prompt you for research topics and autonomously generate research strategies.

### Example Session

```
🤖 Research Assistant
==================================================
🎯 Enter research topic: Machine Learning Ethics

🧠 Researching: Machine Learning Ethics
🔄 Agent is generating search queries and research plan...
--------------------------------------------------

📊 RESEARCH COMPLETED!
📝 Summary: Comprehensive analysis of ethical considerations in ML...

🔍 Key Findings (3):
  1. Bias in algorithmic decision-making systems
  2. Privacy concerns with data collection practices
  3. Transparency requirements for AI systems

🔬 Research Gaps Identified:
  • Long-term societal impact assessment
  • Cross-cultural ethical frameworks

🔄 Generate autonomous follow-up research for 'Machine Learning Ethics'? (y/n):
```

## Configuration

The assistant uses structured output schemas defined in `schemas.py` and research tools from `tools.py`. The research journal automatically saves findings in JSON format for future reference.

## Research Output Structure

Each research session produces:

- **Summary**: Comprehensive overview of findings
- **Key Findings**: List of important discoveries
- **Research Gaps**: Identified areas needing further investigation
- **Sources**: Referenced materials and links
- **Journal Entry**: Persistent storage with metadata

## Contributing

This project demonstrates autonomous AI research capabilities. Feel free to extend the research strategies, add new data sources, or enhance the synthesis algorithms.

## License

MIT License - see LICENSE file for details.