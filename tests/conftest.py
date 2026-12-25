import os

# Tests must never spend real tokens. A fake key is set BEFORE llm.py is imported;
# load_dotenv() does not override variables that already exist, so the real key
# in .env is never used during tests. A forgotten real call fails loudly instead.
os.environ["GROQ_API_KEY"] = "fake-key-for-tests"
os.environ.pop("SQL_DB", None)          # always test against the original Chinook