# Password Checker

This is a small Python command line project that checks whether a password has appeared in known public data breaches.

The project uses the [Have I Been Pwned Pwned Passwords API](https://haveibeenpwned.com/API/v3#PwnedPasswords) in a privacy-friendly way. Instead of sending the actual password to the internet, the script hashes the password locally and only sends the first 5 characters of the hash.

## Why I Built This

Passwords get leaked all the time when companies suffer data breaches. If a leaked password is reused on another website, attackers can try it there too. This is commonly done through credential stuffing or dictionary-style attacks, where attackers test large lists of known usernames and passwords.

The goal of this project was to build a simple tool that answers one question:

```text
Has this password appeared in a known password leak?
```

At the same time, the project needed to avoid a major security mistake: sending the real password to an API.

## What the Program Does

The script accepts one or more passwords from the terminal:

```bash
python3 checkPassword.py mypassword anotherpassword
```

For each password, it:

1. Converts the password into a SHA-1 hash.
2. Sends only the first 5 characters of that hash to the Pwned Passwords API.
3. Receives a list of matching hash suffixes from the API.
4. Checks locally whether the rest of the password hash appears in that list.
5. Prints whether the password was found in known breaches.

Example output:

```text
mypassword was found 12345 times.... you should probably change the password
anotherpassword was not found. carry on with that!
```

## The Thinking Process Behind the Code

### 1. Start With the Problem

The first idea might be to send a password directly to an API and ask:

```text
Is this password leaked?
```

But that would be unsafe. Even if the API is trusted, sending a real password over the network is not a good habit. A password checker should protect the password while checking it.

So the better question became:

```text
How can I check a password without revealing it?
```

### 2. Use Hashing

The project uses Python's built-in `hashlib` module:

```python
import hashlib
```

A hash function converts text into a fixed-looking string. For example, a password can be converted into a SHA-1 hash.

In the code:

```python
sha1password = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
```

This line does a few things:

- `password.encode('utf-8')` converts the password string into bytes.
- `hashlib.sha1(...)` creates a SHA-1 hash object.
- `.hexdigest()` converts the hash into readable hexadecimal text.
- `.upper()` matches the uppercase format used by the API response.

### 3. Use K-Anonymity

Sending the full SHA-1 hash would still reveal too much. Someone could compare that hash against password lists.

The Pwned Passwords API solves this with a technique called k-anonymity.

Instead of sending the full hash, the script splits it:

```python
first5char, tail = sha1password[:5], sha1password[5:]
```

For example:

```text
Full hash:  5BAA61E4C9B93F3F0682250B6CF8331B7EE68FD8
First 5:    5BAA6
Tail:       1E4C9B93F3F0682250B6CF8331B7EE68FD8
```

Only the first 5 characters are sent to the API. The rest stays on the computer.

### 4. Request Matching Hashes From the API

The function `request_api_data()` is responsible for contacting the API:

```python
def request_api_data(query_char):
    url = 'https://api.pwnedpasswords.com/range/' + query_char

    res = requests.get(url)

    if res.status_code != 200:
        raise RuntimeError(f'error fetching: {res.status_code}, check the api and try again')

    return res
```

This function:

- Builds the API URL using the first 5 hash characters.
- Sends a GET request using the `requests` library.
- Checks that the API responded successfully with status code `200`.
- Returns the API response.

### 5. Compare the Hash Tail Locally

The API returns many hash suffixes that match the first 5 characters. Each line looks like this:

```text
HASH_SUFFIX:COUNT
```

The function `get_pass_leak()` loops through those returned suffixes:

```python
def get_pass_leak(hashes, hash_to_check):
    hashes = (line.split(':') for line in hashes.text.splitlines())
    for h, count in hashes:
        if h == hash_to_check:
            return count

    return 0
```

This function:

- Splits the API response into lines.
- Splits each line into a hash suffix and a leak count.
- Compares the returned suffix with the password's own hash tail.
- Returns the number of times the password was found.
- Returns `0` if the password was not found.

### 6. Put the Full Check in One Function

The function `pwned_api_check()` connects all the steps:

```python
def pwned_api_check(password):
    sha1password = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
    first5char, tail = sha1password[:5], sha1password[5:]
    response = request_api_data(first5char)
    return get_pass_leak(response, tail)
```

This keeps the password-checking logic in one place:

1. Hash the password.
2. Split the hash.
3. Ask the API for matching hash prefixes.
4. Compare the tail locally.

### 7. Accept Passwords From the Terminal

The script uses `sys.argv` so passwords can be passed from the command line:

```python
import sys
```

At the bottom of the file:

```python
main(sys.argv[1:])
```

`sys.argv[1:]` means "everything typed after the script name."

So this command:

```bash
python3 checkPassword.py hello test123
```

passes this list into `main()`:

```python
['hello', 'test123']
```

### 8. Loop Through Every Password

The `main()` function checks each password one by one:

```python
def main(args):
    for password in args:
        count = pwned_api_check(password)

        if count:
            print(f'{password} was found {count} times.... you should probably change the password')
        else:
            print(f'{password} was not found. carry on with that!')

    return 'done!'
```

If the API says the password was found, the program warns the user. If the count is `0`, it prints that the password was not found.

## Final Code Structure

The project is built around four main functions:

| Function | Purpose |
| --- | --- |
| `request_api_data(query_char)` | Sends the first 5 hash characters to the API |
| `get_pass_leak(hashes, hash_to_check)` | Checks whether the hash suffix exists in the API response |
| `pwned_api_check(password)` | Hashes one password and checks if it was leaked |
| `main(args)` | Loops through all passwords passed from the terminal |

## How to Run the Project

### 1. Install Requirements

This project uses the `requests` package.

```bash
pip install requests
```

### 2. Run the Script

```bash
python3 checkPassword.py yourpassword
```

You can check multiple passwords at once:

```bash
python3 checkPassword.py password123 qwerty somethingMoreSecure
```

## Example

```bash
python3 checkPassword.py mothilal
```

Example result:

```text
mothilal was found 434 times.... you should probably change the password
```

This means the password has appeared in known public breaches and should not be used.

## Important Security Notes

- Do not reuse passwords across websites.
- If a password appears in a breach, change it immediately.
- Use a password manager to generate long, unique passwords.
- This project does not send your real password to the API.
- This project only checks known breaches, so "not found" does not guarantee that a password is strong.

## What I Learned

While building this project, I learned:

- How to make HTTP requests in Python using `requests`.
- How API status codes like `200` help confirm a successful response.
- How to hash strings using `hashlib`.
- Why passwords should never be stored or sent as plain text.
- How k-anonymity allows safer password checking.
- How to read command-line arguments with `sys.argv`.
- How to split and compare API response data.

## Possible Improvements

Future improvements could include:

- Hide typed passwords using the `getpass` module.
- Add better error handling for network failures.
- Add a `requirements.txt` file.
- Avoid printing the actual password back to the terminal.
- Add tests for the hash-splitting and response-checking logic.
