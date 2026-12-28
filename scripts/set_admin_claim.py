
from api.firebase_auth import initialize_firebase
from firebase_admin import auth


def main():
    initialize_firebase()

    email = input("Enter the Firebase administrator email: ").strip()

    try:
        user = auth.get_user_by_email(email)
    except Exception as error:
        print("Unable to find the Firebase account:", error)
        return

    print("\nAccount found:")
    print("Email:", user.email)
    print("UID:", user.uid)

    claims = user.custom_claims or {}

    if claims.get("admin") is True:
        print("\nThis account already has administrator access.")
        return

    confirmation = input(
        "\nType YES to grant administrator access: "
    ).strip()

    if confirmation != "YES":
        print("Operation cancelled. No changes made.")
        return

    claims["admin"] = True
    auth.set_custom_user_claims(user.uid, claims)

    print("\nSUCCESS: Administrator role assigned.")
    print("Sign out and sign in again to refresh your Firebase token.")


if __name__ == "__main__":
    main()
