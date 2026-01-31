# URL Encoding Passwords in Connection Strings

If your PostgreSQL password contains special characters, they must be URL-encoded in the connection string.

## Common Special Characters and Their Encodings

| Character | URL Encoding |
|-----------|--------------|
| `@`       | `%40`        |
| `#`       | `%23`        |
| `$`       | `%24`        |
| `%`       | `%25`        |
| `&`       | `%26`        |
| `+`       | `%2B`        |
| `=`       | `%3D`        |
| `?`       | `%3F`        |
| `/`       | `%2F`        |
| `:`       | `%3A`        |
| ` ` (space)| `%20` or `+` |

## Example

If your password is: `Shivam@384`

The connection string should be:
```
postgresql+asyncpg://postgres:Shivam%40384@localhost:5432/code_review_bot
```

## Python Helper Script

You can use Python to URL-encode your password:

```python
from urllib.parse import quote

password = "Shivam@384"
encoded = quote(password, safe='')
print(f"Encoded: {encoded}")
# Output: Shivam%40384
```

## Quick Fix

Update line 8 in your `.env` file:

```env
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_ENCODED_PASSWORD@localhost:5432/code_review_bot
```

Replace `YOUR_ENCODED_PASSWORD` with the URL-encoded version of your password.
