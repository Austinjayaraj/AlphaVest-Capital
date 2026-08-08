import os
import base64
from typing import Optional
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from config.settings import GMAIL_CLIENT_ID, GMAIL_CLIENT_SECRET, BASE_DIR

# Scopes required for Gmail sending and Drive file uploading
SCOPES = [
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/drive.file"
]

TOKEN_PATH = BASE_DIR / "token.json"
CREDENTIALS_DICT = {
    "installed": {
        "client_id": GMAIL_CLIENT_ID,
        "client_secret": GMAIL_CLIENT_SECRET,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "redirect_uris": ["http://localhost:8080", "urn:ietf:wg:oauth:2.0:oob"]
    }
}

def get_google_credentials() -> Optional[Credentials]:
    """
    Authenticates user and retrieves Google Credentials for Gmail and Drive.
    Looks for token.json locally; if expired or not found, triggers OAuth flow.
    """
    if not GMAIL_CLIENT_ID or not GMAIL_CLIENT_SECRET:
        return None
        
    creds = None
    if os.path.exists(TOKEN_PATH):
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
        except Exception as e:
            logging.error(f"Error loading token.json: {str(e)}")
            
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception:
                # If refresh fails, re-authenticate
                creds = None
                
        if not creds:
            try:
                flow = InstalledAppFlow.from_client_config(CREDENTIALS_DICT, SCOPES)
                # Run local server to complete authorization
                creds = flow.run_local_server(port=8080, prompt="select_account")
                
                # Save token for future runs
                with open(TOKEN_PATH, "w") as token:
                    token.write(creds.to_json())
            except Exception as e:
                logging.error(f"OAuth authentication failed: {str(e)}")
                return None
                
    return creds

def send_gmail_report(
    recipient: str,
    subject: str,
    body_text: str,
    attachment_path: str = None
) -> bool:
    """
    Constructs and sends an email via Gmail API with an optional attachment.
    Requires Google OAuth credentials.
    """
    creds = get_google_credentials()
    if not creds:
        raise PermissionError("Gmail OAuth credentials are not configured or user is not authenticated.")
        
    try:
        service = build("gmail", "v1", credentials=creds)
        
        # Build MIMEMultipart email content
        message = MIMEMultipart()
        message["to"] = recipient
        message["subject"] = subject
        message["from"] = "me"
        
        message.attach(MIMEText(body_text, "plain"))
        
        if attachment_path and os.path.exists(attachment_path):
            filename = os.path.basename(attachment_path)
            attachment = open(attachment_path, "rb")
            
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename= {filename}"
            )
            message.attach(part)
            attachment.close()
            
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        
        # Send raw message body
        send_result = service.users().messages().send(
            userId="me",
            body={"raw": raw_message}
        ).execute()
        
        logging.info(f"Email sent successfully. ID: {send_result.get('id')}")
        return True
        
    except Exception as e:
        logging.error(f"Gmail send error: {str(e)}")
        raise RuntimeError(f"Failed to send email via Gmail API: {str(e)}")
