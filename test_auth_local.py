# test_auth_local.py
from auth import create_user, authenticate, get_user
import pprint
email = "debug.test@example.com"
password = "Secret123!"

# try to create (ignore failure if already exists)
ok = create_user(email, password, full_name="Debug Test")
print("create_user returned:", ok)

# fetch stored user record (from whichever backend auth.py is using)
u = get_user(email)
print("Stored user record (sensitive fields masked):")
if u:
    safe = dict(u)
    # mask hashed password/salt so we don't print raw secret
    safe['salt'] = safe.get('salt', 'MISSING')
    safe['password_hash'] = safe.get('password_hash', 'MISSING')[:8] + "..." if safe.get('password_hash') else 'MISSING'
    pprint.pprint(safe)
else:
    print("No user found in storage!")

# test authenticate
auth_ok = authenticate(email, password)
print("authenticate(...) returned:", auth_ok)

# test wrong password
print("authenticate with wrong password:", authenticate(email, "wrongpassword"))
