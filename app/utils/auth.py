import requests
from jose import jwt

# Your Clerk instance URL – replace with your own subdomain
CLERK_JWKS_URL = (
    "https://devoted-weevil-71.clerk.accounts.dev/.well-known/jwks.json"
)



# Fetch JWKS keys from Clerk
def get_clerk_jwks():
    return requests.get(CLERK_JWKS_URL).json()

def verify_clerk_token(token: str):
    jwks = get_clerk_jwks()
    header = jwt.get_unverified_header(token)

    key = None
    for k in jwks["keys"]:
        if k["kid"] == header["kid"]:
            key = k
            break
    if not key:
        raise Exception("Public key not found")

    # Decode + verify
    claims = jwt.decode(
        token,
        key,
        algorithms=[key["alg"]],
        options={"verify_aud": False}  # turn off audience check if you don’t set one
    )
    return claims
