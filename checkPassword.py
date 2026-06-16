import requests
import hashlib

def request_api_data(query_char):
    url = 'https://api.pwnedpasswords.com/range/' + query_char

    res = requests.get(url)

    if res.status_code != 200:
        raise RuntimeError(f'error fetching: {res.status_code}, check the api and try again')
    
    return res



def pwned_api_check(password):
    #check password if it exists in API response
    sha1password = hashlib.sha1(password.encode('utf-8')).hexdigit().upper()
    return sha1password
    
