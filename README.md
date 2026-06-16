# Password_Checker

- How are we going to build this tool?
- Well, passwords get leaked all the time.

Facebook has been hacked with data breaches. Equifax, LinkedIn, Yahoo! and all these big companies sometimes get their databases leaked and essentially what happens sometimes is our usernames and passwords get leaked to the public.


- Hackers use something called dictionary attacks, kind of like a Python dictionary uses a massive dictionary with the key and value of a username and password and just tries to log into websites using these massive lists of information.

And this is where we're going to build this check our passwords, but in a more secured way. 

## let's get to our first step of building our secure password checker.

- What i want to do is initially import the requests module. The request module is going to allow us to make a request.

let URL = "https://apicheckpassword.com/" + "my_password"

- we got response 400. Now a response of 400 is not good. because Usually that means unauthorized or something's not right with the API.

We want a response of 200, 200 means Okay, its good.
And the reason this happens is because this is not how the API actually works. here we just gave it a password. But the way that this API works is it uses something called **hashing**

- Now, what does that mean?

Let's say we are saving a user's password to a database. we should never store a user's password in plaintext.

Instead, we want to do something called hash it.

That is, run it through a hashing algorithm to make it gibberish.

So there's many different hashing algorithms, there's MT5, there's SHA256, SHA1

But the key thing is that this API, because we want to be as secure as possible, as well we don't
want to send over our real password. Instead, we want to send this hashed version of our password.

This is still not super secure because anybody can come now and type in and keep guessing, keep guessing, keep guessing and eventually hit on password and see this hash is the exact same one as
this hash.

So they will know that this is our password.


- So this API uses a technique called **K anonymity** and this is actually a modern technique that big companies like Google, Facebook, Netflix, Amazon all use.

K anonymity allows somebody to receive information about us yet still not know who we are.

Now, the way this works is that we only give the first five characters of our hash password.

However, all those passwords are hashed with the SHA1 algorithm. So it's going to look in its database of all these passwords and pick all the hashed passwords that have the first five characters that match this.

This way, this API is never going to know our full hash and therefore never ever be able to guess our
password. They'll just know that we have this tiny bit of a hash function that could match any hundreds of passwords.