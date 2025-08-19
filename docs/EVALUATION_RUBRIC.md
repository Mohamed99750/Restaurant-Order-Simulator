# FoodDash Take-Home Assessment - Evaluation Rubric

## Overview

This rubric is used to evaluate Senior Python Developer candidates on their take-home submission. The assessment is designed to evaluate real-world skills in debugging, system integration, and architectural decision-making while acknowledging the reality of AI-assisted development.

## Scoring Categories

### 1. Functionality & Correctness (40%)

#### Bug Fixes (15%)
- **Excellent (13-15 pts)**: All bugs correctly identified and fixed with robust solutions
  - Race condition properly addressed with atomic operations or locks
  - Order calculation includes quantity multiplication
  - N+1 queries eliminated with proper JOINs
- **Good (10-12 pts)**: Most bugs fixed correctly, minor issues remain
- **Satisfactory (7-9 pts)**: Some bugs fixed, but solutions may be incomplete
- **Needs Improvement (0-6 pts)**: Bugs not properly identified or fixes introduce new issues

#### Event Integration (10%)
- **Excellent (9-10 pts)**: Elegant event processing system with proper error handling
  - Clean separation of concerns
  - Resilient to malformed events
  - Proper logging and monitoring hooks
- **Good (7-8 pts)**: Working integration with minor design issues
- **Satisfactory (5-6 pts)**: Basic integration works but lacks robustness
- **Needs Improvement (0-4 pts)**: Integration incomplete or has major flaws

#### AI-Powered Order Feature (15%)
- **Excellent (13-15 pts)**: 
  - Correctly parses various natural language formats
  - Handles edge cases (misspellings, ambiguous requests)
  - Graceful API failure handling with fallbacks
  - Validates against database before order creation
- **Good (10-12 pts)**: Feature works for standard cases, some edge cases missed
- **Satisfactory (7-9 pts)**: Basic functionality works but limited error handling
- **Needs Improvement (0-6 pts)**: Feature incomplete or fails for common cases

### 2. Architecture & Design (30%)

#### Code Structure (10%)
- **Excellent (9-10 pts)**:
  - Clear separation of concerns
  - Appropriate use of design patterns
  - Modular, reusable components
  - Consistent architectural style
- **Good (7-8 pts)**: Well-structured with minor organizational issues
- **Satisfactory (5-6 pts)**: Adequate structure but could be improved
- **Needs Improvement (0-4 pts)**: Poor organization, difficult to maintain

#### Scalability & Performance (10%)
- **Excellent (9-10 pts)**:
  - Efficient database queries
  - Proper use of async/background tasks
  - Consideration for concurrent operations
  - Resource management (connections, memory)
- **Good (7-8 pts)**: Good performance with minor inefficiencies
- **Satisfactory (5-6 pts)**: Acceptable performance but lacks optimization
- **Needs Improvement (0-4 pts)**: Significant performance issues

#### Error Handling & Resilience (10%)
- **Excellent (9-10 pts)**:
  - Comprehensive error handling
  - Graceful degradation
  - Proper logging and monitoring
  - Idempotent operations where appropriate
- **Good (7-8 pts)**: Good error handling with some gaps
- **Satisfactory (5-6 pts)**: Basic error handling present
- **Needs Improvement (0-4 pts)**: Poor or missing error handling

### 3. Code Quality, Testing & Documentation (30%)

#### Code Quality (10%)
- **Excellent (9-10 pts)**:
  - Clean, readable, Pythonic code
  - Follows PEP 8 standards
  - Meaningful variable/function names
  - Appropriate comments where needed
- **Good (7-8 pts)**: Generally clean code with minor style issues
- **Satisfactory (5-6 pts)**: Readable but inconsistent style
- **Needs Improvement (0-4 pts)**: Difficult to read or understand

#### Testing (10%)
- **Excellent (9-10 pts)**:
  - Comprehensive test coverage
  - Tests for bug fixes proving the fix
  - Unit and integration tests
  - Edge case testing
- **Good (7-8 pts)**: Good test coverage with some gaps
- **Satisfactory (5-6 pts)**: Basic tests present
- **Needs Improvement (0-4 pts)**: Minimal or no tests

#### Documentation & DECISIONS.md (10%)
- **Excellent (9-10 pts)**:
  - Thorough DECISIONS.md with clear reasoning
  - Honest discussion of AI tool usage
  - Well-documented trade-offs
  - Clear setup instructions
- **Good (7-8 pts)**: Good documentation with minor omissions
- **Satisfactory (5-6 pts)**: Basic documentation provided
- **Needs Improvement (0-4 pts)**: Poor or missing documentation

## Senior-Level Indicators (Green Flags)

### Technical Excellence
- Proactive refactoring beyond just fixing bugs
- Consistent use of type hints
- Proper dependency injection
- Database transaction management
- Efficient use of Python features (generators, context managers, etc.)

### Architectural Thinking
- Clear reasoning for architectural choices in DECISIONS.md
- Consideration of non-functional requirements (monitoring, logging, metrics)
- Forward-thinking design that anticipates future needs
- Proper abstraction layers

### Professional Practices
- Git history shows iterative development
- Meaningful commit messages
- Configuration management (environment variables, config files)
- Security considerations (no hardcoded secrets, SQL injection prevention)
- Performance profiling or benchmarking

### AI Tool Integration
- Transparent about AI usage
- Shows ability to validate and improve AI-generated code
- Uses AI as a tool rather than a crutch
- Demonstrates understanding of the code, not just copy-paste

## Red Flags

### Technical Issues
- Bugs "fixed" by patching symptoms rather than root causes
- No tests for bug fixes
- Introduces new bugs while fixing others
- Poor exception handling (bare except clauses, swallowing errors)
- Security vulnerabilities (SQL injection, exposed secrets)

### Code Quality Issues
- Obviously AI-generated code without refinement
- Inconsistent coding style
- No error handling for external API calls
- Hardcoded values that should be configurable
- Copy-pasted code without understanding

### Process Issues
- Missing or shallow DECISIONS.md
- No consideration of edge cases
- Over-engineering simple problems
- Under-engineering complex problems
- No evidence of testing the solution

### Documentation Issues
- Unclear or missing setup instructions
- No explanation of design decisions
- Claims to have fixed bugs without evidence
- Vague or generic explanations in DECISIONS.md

## Scoring Guide

- **90-100**: Exceptional senior developer, shows mastery and leadership potential
- **80-89**: Strong senior developer, ready for complex projects
- **70-79**: Solid developer with senior potential, may need guidance in some areas
- **60-69**: Mid-level developer, not quite ready for senior responsibilities
- **Below 60**: Needs significant improvement before senior-level consideration

## Interview Discussion Points

Based on the submission, prepare to discuss:

1. **Trade-offs**: Why did they choose specific solutions over alternatives?
2. **Scaling**: How would their solution handle 1000x traffic?
3. **Production Readiness**: What would they add before deploying to production?
4. **Team Collaboration**: How would they onboard a new developer to this codebase?
5. **AI Usage**: How do they validate AI-generated solutions?

## Final Notes

Remember that this assessment is designed to evaluate problem-solving, not perfection. Look for:
- Clear thinking and communication
- Practical solutions to real problems
- Understanding of trade-offs
- Ability to work with existing code
- Professional development practices

The DECISIONS.md file is often more revealing than the code itself, as it shows the candidate's thought process and decision-making abilities.