# FoodDash Take-Home Assessment - Submission Guidelines

## Submission Process

### 1. Repository Setup

Create a **private** Git repository on your preferred platform (GitHub, GitLab, Bitbucket) and ensure your commits show your development process.

**Repository Structure:**
```
fooddash-solution/
├── app/                    # Your updated application code
├── database/              # Database files and scripts
├── tests/                 # Your test files
├── docs/                  # Any additional documentation
├── Dockerfile             # Container configuration
├── requirements.txt       # Updated dependencies
├── README.md             # Updated with your instructions
├── DECISIONS.md          # Your technical decisions document
└── .gitignore
```

### 2. Required Deliverables Checklist

Before submitting, ensure you have:

- [ ] Fixed all three identified bugs
- [ ] Implemented event processing system
- [ ] Created AI-powered order feature
- [ ] Written comprehensive tests
- [ ] Created Dockerfile
- [ ] Updated README.md with setup instructions
- [ ] Completed DECISIONS.md document
- [ ] Verified everything runs correctly

### 3. Testing Your Submission

Before submitting, test your solution from scratch:

```bash
# Clone your repository to a new location
git clone [your-repo-url] test-submission
cd test-submission

# Follow your own README instructions
# Ensure everything works without additional steps
```

### 4. Submission Format

**Option A: Repository Access**
1. Add the reviewer as a collaborator: `reviewer@fooddash.example.com`
2. Email the repository URL to: `assessment@fooddash.example.com`

**Option B: Archive Submission**
1. Create a ZIP/TAR archive of your repository (including .git folder)
2. Upload to a file sharing service
3. Email the download link to: `assessment@fooddash.example.com`

### 5. Email Template

```
Subject: FoodDash Senior Python Developer Assessment - [Your Name]

Hi FoodDash Team,

I've completed the take-home assessment. Here are my submission details:

Repository URL: [URL]
- or -
Archive Download: [URL]

Key Highlights:
- [Brief mention of any interesting approaches]
- [Any assumptions or decisions worth noting]

Time Spent: [X] hours over [Y] days

Please let me know if you have any issues accessing the submission.

Best regards,
[Your Name]
[Your Contact Info]
```

## What We're Looking For

### Code Quality Indicators

✅ **Do Submit:**
- Clean, well-organized code
- Meaningful commit messages
- Proper error handling
- Comprehensive tests
- Clear documentation

❌ **Don't Submit:**
- Unrefactored AI-generated code
- Code with obvious security issues
- Incomplete implementations
- Solutions without tests
- Generic or missing DECISIONS.md

### DECISIONS.md Quality

Your DECISIONS.md should demonstrate:
- **Analytical Thinking**: How you approach problems
- **Technical Depth**: Understanding of the issues and solutions
- **Pragmatism**: Practical trade-offs and constraints
- **Communication**: Clear explanation of complex topics
- **Honesty**: Transparent about AI usage and limitations

### Common Mistakes to Avoid

1. **Over-Engineering**
   - Don't add unnecessary complexity
   - Focus on solving the stated problems well

2. **Under-Documentation**
   - Don't assume we know your thought process
   - Explain the "why" behind your decisions

3. **Ignoring Edge Cases**
   - Consider error scenarios
   - Handle invalid inputs gracefully

4. **Poor Git Hygiene**
   - Don't submit everything in one commit
   - Show your development process

5. **Missing Tests for Bug Fixes**
   - Always prove bugs existed and are fixed
   - Include both positive and negative test cases

## Questions?

**For Technical Clarifications Only:**
- Email: assessment@fooddash.example.com
- Response time: Within 24 hours
- We can clarify requirements but cannot provide implementation guidance

**Acceptable Questions:**
- "Does the 'price' field in the database include tax?"
- "Should the event processor handle multiple events in one request?"
- "Is there a preferred AI service for the natural language processing?"

**Unacceptable Questions:**
- "How do I fix the race condition?"
- "What's the best architecture for event processing?"
- "Can you review my code?"

## Final Tips

1. **Start with the README**: Understand the full scope before coding
2. **Fix bugs first**: This helps you understand the codebase
3. **Test incrementally**: Don't wait until the end to test
4. **Document as you go**: Don't leave DECISIONS.md for last
5. **Ask for clarification early**: Don't make assumptions if unsure

Good luck with your submission!