# Password Tool

A password generator and password strength checker built with Python and Streamlit.

## Features

**Generator**
- Random passwords from 8 to 64 characters, chosen with a slider
- Choose character types: uppercase, lowercase, numbers, symbols
- Choose exactly which symbols are allowed (some websites reject certain symbols)
- Pattern mode: describe a template like `LLLL-DDDD-SS` (L = letter, D = digit, S = symbol)
- Guarantees at least one character from every selected type
- Option to avoid look-alike characters (0 O o 1 l I |)
- Uses Python's `secrets` module (cryptographically secure), not `random`

**Checker**
- Score out of 7 based on length and character variety
- Penalties for repeated characters and sequences like `abc` or `123`
- Checks against about 97,000 real leaked passwords
- Estimated entropy in bits and tips to improve

## Run it on your computer

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Limitations

- Entropy is an estimate. It assumes every character was picked randomly, so it overestimates passwords that people made up.
- The leaked-password check only catches exact matches, not variations like `Password1!`.
- Long passphrases made of simple words are scored lower than they deserve.

## Privacy

Run locally, nothing leaves your computer. On a hosted demo, typed passwords reach the server, so never enter real passwords there.

## Credits

The common-password list (`common_passwords.txt`) comes from the UK National Cyber Security Centre's
100k most used passwords list, as published in the [SecLists](https://github.com/danielmiessler/SecLists) project.