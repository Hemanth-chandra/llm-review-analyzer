
from text_to_sql import is_safe, run_sql

print("lock 2:", is_safe("DELETE FROM Customer"))
print("lock 2:", is_safe("SELECT 1; DROP TABLE Customer"))
print("lock 2:", is_safe("SELECT COUNT(*) FROM Customer;"))

try:
    run_sql("DELETE FROM Customer")
except Exception as e:
    print("lock 3:", type(e).__name__, e)
