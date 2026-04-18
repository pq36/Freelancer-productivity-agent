from utils.gmail_script import read_gmail_messages


class EmailAgent:

    def fetch_unread_emails(self):
        emails = read_gmail_messages()

        # Return structured emails
        return emails