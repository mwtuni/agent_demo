# AI Agent Collaboration Demo

A flexible multi-agent system for collaborative problem-solving across any domain. The system features configurable AI agents that work together under supervision to solve complex problems through structured dialogue and evaluation.

## Features

- **Domain Agnostic**: Works across any field - engineering, culinary, business, creative projects, etc.
- **Configurable Agents**: Set agent names, roles, and personalities via YAML configuration
- **Real-Time Progress Display**: Watch agents discuss and refine solutions in real-time
- **Flexible Backend Support**: Works with OpenAI GPT models and local Ollama models
- **Structured Evaluation**: Configurable scoring system with domain-specific criteria
- **Professional Output**: Clean, organized conversation transcripts
- **Comprehensive Testing**: Full test suite with validation

## System Architecture

- **Agents**: Configurable AI entities with customizable names and specialized roles
- **Backends**: Pluggable LLM providers (OpenAI, Ollama)
- **Orchestrator**: Manages multi-agent conversations with real-time progress display
- **Configuration**: YAML-based setup for any problem domain

## Requirements

- Python 3.8+
- OpenAI API key (for OpenAI models) or Ollama running locally
- See `requirements.txt` for Python dependencies

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd agent_demo
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your API key (if using OpenAI):
```bash
export OPENAI_API_KEY="your-api-key-here"
```

4. If using Ollama, ensure it's running locally:
```bash
ollama serve
ollama pull llama3.2:latest  # or your preferred model
```

## Usage

### Basic Usage

Run the demo with the default configuration:
```bash
python main.py
```

### Custom Configuration

Create your own config file and run:
```bash
python main.py my_config.yaml
```

### Running Tests

Run the comprehensive test suite:
```bash
python test_agents.py
```

## Configuration

The system is configured via `config.yaml`. Key sections:

### Agent Configuration
```yaml
agents:
  designerA:
    name: "Alex"                    # Configurable agent name
    role_description: "Solutions Architect"  # Display role description
    backend: openai                 # "openai" or "ollama"
    model: gpt-4o-mini
    temperature: 0.7
    system_prompt: |                # Agent's system prompt
      You are Alex, an expert Solutions Architect. Your role is to...
      [Full prompt defining agent behavior and expertise]
  designerB:
    name: "Jordan"                  # Configurable agent name
    role_description: "Implementation Specialist"
    backend: ollama
    model: llama3.2:latest
    temperature: 0.4
    system_prompt: |                # Agent's system prompt
      You are Jordan, an expert Implementation Specialist. Your role is to...
      [Full prompt defining agent behavior and expertise]
  judge:
    name: "Morgan"                  # Configurable agent name
    role_description: "Project Evaluator"
    backend: openai
    model: gpt-4o
    temperature: 0.2
    system_prompt: |                # Agent's system prompt
      You are Morgan, the project evaluator. Your role is to...
      [Full prompt defining agent behavior and expertise]
```

### Problem Definition
```yaml
problem:
  id: "current"
  title: "Your Problem Title"      # Any domain
  description: "Detailed problem description..."
  constraints:
    budget_usd: 2500                # Adapt to domain
    max_time_hours: 8
    specific_requirements: "Domain-specific constraints..."
```

### Orchestration Policy
```yaml
policy:
  decision_keyword: "DECISION:"
  critical_dimensions: ["Budget", "Time", "Dietary Requirements"]  # Domain-specific
  stop_threshold_total: 20
  stop_threshold_critical: 4
```

## Example Output

The system produces real-time collaborative conversations between named agents:

```
Initializing agents...

Validating agent initialization...
SUCCESS: Agent 'Alex' (Solutions Architect) initialized successfully
SUCCESS: Agent 'Jordan' (Implementation Specialist) initialized successfully  
SUCCESS: Agent 'Morgan' (Project Evaluator) initialized successfully

Testing agent functionality...
SUCCESS: Agent 'Alex' responded successfully
SUCCESS: Agent 'Jordan' responded successfully
SUCCESS: Agent 'Morgan' responded successfully

SUCCESS: Orchestrator initialized with 2 designers and 1 judge
Starting problem resolution...

[MORGAN] Opening Brief: [Problem Title]
Problem: [Problem description based on your configuration]...

[ALEX] Initial Proposal:
[Agent discusses high-level approach and key considerations]...

[JORDAN] Implementation Analysis:
[Agent provides detailed implementation plan and logistics]...

[MORGAN] Evaluation (Round 1)
Scores: [Criteria]=X, [Criteria]=Y, [Criteria]=Z, Total=XX
CONTINUE: [Guidance for next steps]...
## Domain Flexibility

The system is completely domain-agnostic and can be adapted to any problem area through configuration:

### Example Domains
- **Engineering**: Product design, system architecture, technical solutions
- **Business**: Strategy planning, process optimization, project management
- **Creative Projects**: Event planning, marketing campaigns, content creation
- **Culinary Arts**: Menu planning, restaurant design, catering logistics
- **Research**: Literature review, hypothesis formation, methodology design
- **Any Domain**: Simply update configuration files - no code changes needed

### Quick Domain Change
1. Update `problem` section in `config.yaml` with new domain specifics
2. Modify `critical_dimensions` to match domain requirements  
3. Update agent `system_prompt` fields for domain expertise
4. Adjust agent names and role descriptions as needed
5. Run the system - all orchestration logic remains unchanged

## Architecture Details

### Configurable Agent System
- **Designer A**: Configurable name and role (e.g., architect, strategist, creator)
- **Designer B**: Configurable name and role (e.g., implementer, analyst, executor)
- **Judge**: Configurable name and role (e.g., evaluator, facilitator, validator)
- **Agent Personalities**: Each agent develops distinct communication style through prompts

### Backend Abstraction
- **Unified Interface**: Seamless switching between OpenAI and Ollama
- **Model Flexibility**: Different models for different agent personalities
- **Error Handling**: Robust JSON parsing and response validation

### Orchestrator
- **Real-Time Display**: Watch agents collaborate as conversations happen
- **Turn Management**: Coordinates agent conversations with proper flow
- **Scoring System**: Evaluates progress across multiple dimensions
- **Policy Enforcement**: Applies configurable collaboration rules

### Error Handling
- **JSON Parsing**: Robust handling of streaming and malformed responses
- **Validation**: Comprehensive agent initialization checks
- **Graceful Degradation**: Continues operation when possible

## File Structure

```
agent_demo/
├── main.py              # Main application entry point
├── agent.py             # Agent class definition
├── backends.py          # LLM backend implementations
├── orchestrator.py      # Multi-agent orchestration logic
├── config.yaml          # Complete configuration (agents, prompts, problem)
├── test_agents.py       # Comprehensive test suite
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── LICENSE             # MIT license
```

## Testing

The project includes comprehensive tests covering:

- Agent initialization and validation
- Backend communication (OpenAI, Ollama)
- Orchestrator setup and configuration
- Error handling and edge cases
- Configuration file validation

Run tests with detailed output:
```bash
python test_agents.py
```

## Troubleshooting

### Common Issues

1. **JSON Decode Error**: Ensure Ollama is running and accessible at `localhost:11434`
2. **OpenAI API Errors**: Check your API key is set correctly
3. **Import Errors**: Ensure all dependencies are installed via `pip install -r requirements.txt`
4. **Agent Name Issues**: Ensure config.yaml uses the correct agent names (susan, phil, gordon)

### Debug Mode

For verbose output and debugging information, modify the logging level in the code or use the test suite for isolated testing of components.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- Built with support for OpenAI GPT models and Ollama local models
- Inspired by multi-agent collaboration research and domain-agnostic problem solving

