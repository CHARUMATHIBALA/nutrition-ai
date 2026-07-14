
import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.models import User

# Email of user to delete
email_to_delete = "divya@gmail.com"

# Find the user
user = User.get_by_email(email_to_delete)

if user:
    print(f"Found user: {user.name} (ID: {user.id})")
    # Delete the user
    success = User.delete(user.id)
    if success:
        print(f"Successfully deleted user with email {email_to_delete}")
    else:
        print(f"Failed to delete user with email {email_to_delete}")
else:
    print(f"No user found with email {email_to_delete}")
