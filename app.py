import math
import secrets
import string
from pathlib import Path
import streamlit as st

LOOK_ALIKES = "0Oo1lI|"

SMALL_LIST = {
    "password", "password1", "passw0rd", "123456", "12345678", "123456789",
    "qwerty", "qwerty123", "abc123", "letmein", "welcome", "admin",
    "iloveyou", "monkey", "dragon", "football", "sunshine", "111111", "000000",
}


@st.cache_data
def load_common_passwords():
    file_path = Path(__file__).parent / "common_passwords.txt"
    if file_path.exists():
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return {line.strip().lower() for line in f if line.strip()}
    return SMALL_LIST


def remove_look_alikes(text):
    return "".join(c for c in text if c not in LOOK_ALIKES)


def generate_password(length, groups):
    all_characters = "".join(groups)

    # Step 1: one guaranteed character from each group
    chars = [secrets.choice(group) for group in groups]

    # Step 2: fill the remaining spots from all groups together
    while len(chars) < length:
        chars.append(secrets.choice(all_characters))

    # Step 3: shuffle so the guaranteed characters are not always first
    secrets.SystemRandom().shuffle(chars)

    return "".join(chars)


def generate_from_pattern(pattern, letters, digits, symbols):
    password = ""
    for ch in pattern:
        if ch == "L":
            password += secrets.choice(letters)
        elif ch == "D":
            password += secrets.choice(digits)
        elif ch == "S":
            password += secrets.choice(symbols)
        else:
            password += ch
    return password


def has_repeats(password):
    for i in range(len(password) - 2):
        if password[i] == password[i + 1] == password[i + 2]:
            return True
    return False


def has_sequence(password):
    text = password.lower()
    for i in range(len(text) - 2):
        a, b, c = ord(text[i]), ord(text[i + 1]), ord(text[i + 2])
        if abs(b - a) == 1 and b - a == c - b:
            return True
    return False


def check_password(password):
    if password.lower() in load_common_passwords():
        return 0, "Weak", ["This is a very common password. Attackers try these first."], 0

    score = 0
    pool = 0
    feedback = []
    length = len(password)

    # Length points
    if length >= 8:
        score += 1
    if length >= 12:
        score += 1
    if length >= 16:
        score += 1
    if length < 12:
        feedback.append("Longer is stronger. Aim for 12 or more characters.")

    # Variety points
    if any(c.islower() for c in password):
        score += 1
        pool += 26
    else:
        feedback.append("Add lowercase letters.")

    if any(c.isupper() for c in password):
        score += 1
        pool += 26
    else:
        feedback.append("Add uppercase letters.")

    if any(c.isdigit() for c in password):
        score += 1
        pool += 10
    else:
        feedback.append("Add numbers.")

    if any(c in string.punctuation for c in password):
        score += 1
        pool += 32
    else:
        feedback.append("Add symbols.")

    # Penalties
    if has_repeats(password):
        score -= 1
        feedback.append("Avoid repeating the same character 3 times in a row.")

    if has_sequence(password):
        score -= 1
        feedback.append("Avoid sequences like abc or 123.")

    score = max(score, 0)

    if score <= 3:
        label = "Weak"
    elif score <= 5:
        label = "Medium"
    else:
        label = "Strong"

    entropy = length * math.log2(pool) if pool > 0 else 0
    return score, label, feedback, entropy


def show_strength(password):
    score, label, feedback, entropy = check_password(password)

    st.progress(score / 7)

    message = f"Strength: {label} (score {score} out of 7)"
    if label == "Weak":
        st.error(message)
    elif label == "Medium":
        st.warning(message)
    else:
        st.success(message)

    st.write(f"Estimated entropy: about {entropy:.0f} bits")

    for tip in feedback:
        st.write("- " + tip)


st.title("Password Tool")
st.info(
    "Demo app: don not use your real password here."
    "For real use, download the code and run it in your own computer."
)

# ---------- Generator ----------
st.header("Password Generator")

mode = st.radio("Mode", ["Random", "Pattern"], horizontal=True)

if mode == "Random":
    length = st.slider("Password length", min_value=8, max_value=64, value=16)
    st.subheader("Characters to include")
    use_upper = st.checkbox("Uppercase letters (A-Z)", value=True)
    use_lower = st.checkbox("Lowercase letters (a-z)", value=True)
    use_digits = st.checkbox("Numbers (0-9)", value=True)
    use_symbols = st.checkbox("Symbols", value=True)
else:
    pattern = st.text_input("Pattern", value="LLLL-DDDD-SS")
    st.caption("L = letter, D = digit, S = symbol. Other characters stay as typed.")

allowed_symbols = st.text_input(
    "Allowed symbols (delete any that the website does not accept)",
    value="!@#$%^&*()-_=+",
)

avoid_look_alikes = st.checkbox("Avoid look-alike characters (0 O o 1 l I |)")

if st.button("Generate Password"):
    symbols = "".join(set(allowed_symbols.replace(" ", "")))
    upper_chars = string.ascii_uppercase
    lower_chars = string.ascii_lowercase
    digit_chars = string.digits

    if avoid_look_alikes:
        symbols = remove_look_alikes(symbols)
        upper_chars = remove_look_alikes(upper_chars)
        lower_chars = remove_look_alikes(lower_chars)
        digit_chars = remove_look_alikes(digit_chars)

    result = None

    if mode == "Random":
        groups = []
        if use_upper:
            groups.append(upper_chars)
        if use_lower:
            groups.append(lower_chars)
        if use_digits:
            groups.append(digit_chars)
        if use_symbols:
            if symbols == "":
                st.warning("Symbols are ticked, but no symbols are available, so none were used.")
            else:
                groups.append(symbols)

        if len(groups) == 0:
            st.error("Please select at least one character type.")
        else:
            result = generate_password(length, groups)
    else:
        if len(pattern) < 8 or len(pattern) > 64:
            st.error("The pattern must be between 8 and 64 characters long.")
        elif "S" in pattern and symbols == "":
            st.error("Your pattern uses S, but no symbols are available.")
        else:
            result = generate_from_pattern(
                pattern, upper_chars + lower_chars, digit_chars, symbols
            )

    if result:
        st.code(result)
        show_strength(result)

# ---------- Checker ----------
st.divider()
st.header("Password Checker")
st.caption(f"Checking against {len(load_common_passwords()):,} known common passwords.")

password_to_check = st.text_input("Type a password to check", type="password")

if password_to_check:
    show_strength(password_to_check)