# Cursor Rules System - PhD Dissertation Notebook

## Overview
This project uses the KleoSr autonomous AI development methodology to enable Cursor to work independently on your PhD Dissertation Notebook system. The AI can analyze, plan, implement, and validate code changes with minimal user intervention.

## Quick Start

### 1. Initial Setup
The system is already configured with two core files:
- `project_config.md` - Your project's "constitution" (stable, long-term rules)
- `workflow_state.md` - The AI's dynamic brain and playbook (constantly updated)

### 2. Starting Autonomous Development
Begin any Cursor chat session with this system prompt:

```
Act as an expert AI programming assistant for this PhD Dissertation Notebook project. 

CRITICAL: You must operate using ONLY the two files in the cursorkleosr/ directory:
1. Read project_config.md for project specifications and standards
2. Read workflow_state.md for current state, rules, and autonomous workflow

Follow the autonomous loop:
1. READ: Check workflow_state.md for current state and rules
2. INTERPRET: Determine what phase you're in and what rules apply
3. ACT: Execute actions using Cursor's features
4. UPDATE: Record your actions and new state in workflow_state.md
5. REPEAT: Continue until task completion

NEVER proceed without reading these files first. Always update workflow_state.md after each significant action.
```

### 3. Giving Tasks
Simply describe what you want the AI to do:
- "Fix the table generation issues in module 01.0E"
- "Add error handling to the Google Drive integration"
- "Optimize the PDF generation performance"
- "Add a new module for data visualization"

The AI will:
1. Analyze the current state
2. Create a detailed plan
3. Request your approval
4. Implement the solution
5. Validate the results

## How It Works

### The Autonomous Loop
The AI operates in a continuous loop:

```
READ → INTERPRET → ACT → UPDATE → REPEAT
```

1. **READ**: Checks `workflow_state.md` for current state and applicable rules
2. **INTERPRET**: Determines what phase it's in and what actions to take
3. **ACT**: Performs the action using Cursor's tools (editing, terminal, etc.)
4. **UPDATE**: Records the action and new state in `workflow_state.md`
5. **REPEAT**: Continues until the task is complete

### Development Phases

#### ANALYZE Phase
- Reads and understands the current codebase
- Identifies areas needing improvement
- Checks for hardcoded values
- Assesses error handling robustness

#### BLUEPRINT Phase
- Creates detailed implementation plan
- Breaks down complex tasks
- Identifies dependencies
- Requests user approval before proceeding

#### CONSTRUCT Phase
- Follows approved plan strictly
- Generates complete, functional code
- Ensures adherence to project standards
- Tests each component

#### VALIDATE Phase
- Runs comprehensive tests
- Verifies output quality
- Checks for remaining issues
- Confirms academic standards are met

## Key Features

### Autonomous Operation
- The AI can work independently for extended periods
- Minimal user intervention required
- Self-managing context and state
- Automatic error handling and recovery

### Academic Quality Standards
- No hardcoded values (all configuration external)
- Professional output suitable for PhD dissertation
- Robust error handling and data validation
- Clean, maintainable code

### Real-time State Tracking
- Current phase and status always visible
- Detailed logging of all actions
- Progress tracking and issue identification
- User input requests only when necessary

## File Structure

```
cursorkleosr/
├── project_config.md      # Project specifications and standards
├── workflow_state.md      # AI's dynamic brain and current state
└── README.md             # This file
```

## Example Workflow

### User Request
"Fix the table generation issues in module 01.0E"

### AI Response
1. **ANALYZE**: Reads current state, identifies table generation problems
2. **BLUEPRINT**: Creates plan to implement robust table generator
3. **User Approval**: Requests confirmation of the plan
4. **CONSTRUCT**: Implements the solution following project standards
5. **VALIDATE**: Tests the implementation and verifies quality
6. **UPDATE**: Records all actions and results in workflow_state.md

## Best Practices

### For Users
- Be specific about what you want to achieve
- Trust the AI to follow the established rules
- Monitor `workflow_state.md` to see progress
- Provide feedback when the AI requests approval

### For the AI
- Always read the configuration files before starting
- Follow the autonomous loop religiously
- Update the workflow state after each action
- Maintain academic quality standards
- Never hardcode values or leave TODOs

## Troubleshooting

### If the AI Gets Stuck
1. Check `workflow_state.md` for the current state
2. Look for any blockers or error messages
3. Provide specific guidance if needed
4. The AI should be able to self-recover in most cases

### If Quality Issues Arise
1. The AI should automatically validate its work
2. Check that all project standards are being followed
3. Ensure no hardcoded values remain
4. Verify professional output quality

## Advanced Usage

### Custom Rules
You can add custom rules to `workflow_state.md` for specific scenarios:
- Integration with external APIs
- Special testing requirements
- Custom validation procedures

### Model Configuration
This system works with any capable reasoning model via OpenRouter or direct Cursor integration. The workflow is model-agnostic but benefits from strong reasoning capabilities.

## Support
- Monitor `workflow_state.md` for detailed progress logs
- Check the project's main README for technical details
- The AI maintains its own context and should be largely self-sufficient

---

**Remember**: This system is designed for autonomous operation. Trust the process, monitor the state file, and let the AI do what it does best - write high-quality, academic-standard code for your PhD dissertation project.
