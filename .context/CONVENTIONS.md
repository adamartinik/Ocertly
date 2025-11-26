# Coding Conventions

## Python Style
- Python 3.10+
- Type hints for all functions
- PEP 8 compliant
- Max line length: 100
- Docstrings for all public functions

## Project Principles
1. **Simplicity First** - Avoid premature optimization
2. **Fail Fast** - Validate early, fail clearly
3. **User Feedback** - Always show progress/status
4. **Clean Code** - Readable > Clever

## Streamlit Patterns

### Good ✅
```python
@st.cache_data
def load_model():
    return expensive_operation()

with st.spinner("Processing..."):
    result = process_file()
    
if result:
    st.success("✅ Done!")
else:
    st.error("❌ Failed")
```

### Bad ❌
```python
# Don't do this
result = process_file()  # No feedback
# No caching
# No error handling
```

## File Naming
- `snake_case` for files and functions
- `PascalCase` for classes
- Clear, descriptive names

## Commit Messages
```
feat: Add LandingAI processor
fix: Handle empty PDFs
docs: Update README
refactor: Simplify file handler
```