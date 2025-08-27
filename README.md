# AI Agent Collaboration Demo

A multi-agent system that demonstrates collaborative problem-solving between AI agents. The system features two designer agents that work together under the supervision of a judge agent to solve complex engineering problems.

## Features

- **Multi-Agent Architecture**: Two designer agents collaborate on problem-solving
- **Judge-Moderated System**: A judge agent guides the conversation and evaluates progress
- **Flexible Backend Support**: Works with both OpenAI GPT models and local Ollama models
- **Configurable Orchestration**: Customizable collaboration policies and scoring systems
- **Professional Output**: Clean, structured conversation transcripts
- **Comprehensive Testing**: Full test suite with agent validation

## System Architecture

- **Agents**: Autonomous AI entities with specific roles (designer/judge)
- **Backends**: Pluggable LLM providers (OpenAI, Ollama)
- **Orchestrator**: Manages multi-agent conversations and scoring
- **Configuration**: YAML-based setup for problems and agent configurations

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
    backend: openai        # "openai" or "ollama"
    model: gpt-4o-mini
    temperature: 0.7
  designerB:
    backend: ollama
    model: llama3.2:latest
    temperature: 0.4
  judge:
    backend: openai
    model: gpt-4o
    temperature: 0.2
```

### Problem Definition
```yaml
problem:
  id: "current"
  title: "Your Problem Title"
  description: "Detailed problem description..."
  constraints:
    budget_meur: 2.5
    max_mass_t: 18.0
    safety: "Safety requirements..."
```

### Orchestration Policy
```yaml
policy:
  decision_keyword: "DECISION:"
  critical_dimensions: ["Budget", "Mass", "Safety"]
  stop_threshold_total: 20
  stop_threshold_critical: 4
```

## Example Output

The system produces structured conversations between agents:

```
Initializing agents...

Validating agent initialization...
[PASS] Agent 'Designer A' initialized successfully
[PASS] Agent 'Designer B' initialized successfully
[PASS] Agent 'Judge' initialized successfully

Testing agent functionality...
[PASS] Agent 'Designer A' responded successfully
[PASS] Agent 'Designer B' responded successfully
[PASS] Agent 'Judge' responded successfully

[PASS] Orchestrator initialized with 2 designers and 1 judge
Starting problem resolution...

=== Judge ===
Opening Brief:
Title: Underground DTH Drilling Device for Hard Rock
...

=== Designer A ===
Proposal:
1. High-Level Structure:
   - Modular Hammer System: Design interchangeable hammers...
...
```

## Architecture Details

### Agent System
- **Agent Class**: Generic agent with configurable roles and backends
- **Backend Abstraction**: Unified interface for different LLM providers
- **System Prompts**: Role-specific prompts for designers and judges

### Orchestrator
- **Turn Management**: Coordinates agent conversations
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
├── prompts.py           # System prompts for different roles
├── config.yaml          # Default configuration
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
- Inspired by multi-agent collaboration research
- Uses modern Python features and best practices
