from fastapi import Header, HTTPException

# TEMPORARY: replaced by Member 1's real login (JWT + require_role) later.
DEMO_USERS = {
    1: {"id": 1, "name": "Demo Director", "role": "director"},
    2: {"id": 2, "name": "Kamal (Cinematographer)", "role": "team_member"},
    3: {"id": 3, "name": "Nimali (Art Dept)", "role": "team_member"},
}


def get_current_user(x_demo_user: int = Header(default=1)):
    user = DEMO_USERS.get(x_demo_user)
    if not user:
        raise HTTPException(status_code=401, detail="Unknown demo user")
    return user
