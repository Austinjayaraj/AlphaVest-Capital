import os
import logging
from typing import List, Dict, Any, Optional
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from tools.gmail_tool import get_google_credentials
from config.settings import GOOGLE_DRIVE_FOLDER_ID

def is_drive_configured() -> bool:
    """Checks if Google Drive credentials and folder settings are available."""
    creds = get_google_credentials()
    return creds is not None

def upload_report_to_drive(file_path: str) -> Optional[str]:
    """
    Uploads a local report file to Google Drive.
    Places it in GOOGLE_DRIVE_FOLDER_ID if defined, otherwise in the root.
    Returns the file ID if successful.
    """
    if not os.path.exists(file_path):
        logging.error(f"Upload failed: File not found at {file_path}")
        return None
        
    creds = get_google_credentials()
    if not creds:
        logging.warning("Google Drive credentials not available. Skipping upload.")
        return None
        
    try:
        service = build("drive", "v3", credentials=creds)
        filename = os.path.basename(file_path)
        
        file_metadata = {
            "name": filename,
            "mimeType": "text/markdown"
        }
        
        if GOOGLE_DRIVE_FOLDER_ID:
            file_metadata["parents"] = [GOOGLE_DRIVE_FOLDER_ID]
            
        media = MediaFileUpload(file_path, mimetype="text/markdown", resumable=True)
        
        drive_file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields="id"
        ).execute()
        
        file_id = drive_file.get("id")
        logging.info(f"File uploaded successfully to Google Drive. File ID: {file_id}")
        return file_id
        
    except Exception as e:
        logging.error(f"Google Drive upload failed: {str(e)}")
        return None

def list_drive_reports() -> List[Dict[str, Any]]:
    """
    Lists reports saved in the AlphaVest Drive Folder.
    """
    creds = get_google_credentials()
    if not creds:
        return []
        
    try:
        service = build("drive", "v3", credentials=creds)
        
        query = "mimeType = 'text/markdown' or mimeType = 'text/plain'"
        if GOOGLE_DRIVE_FOLDER_ID:
            query = f"'{GOOGLE_DRIVE_FOLDER_ID}' in parents and ({query})"
            
        results = service.files().list(
            q=query,
            pageSize=20,
            fields="files(id, name, createdTime, webViewLink)"
        ).execute()
        
        return results.get("files", [])
        
    except Exception as e:
        logging.error(f"Failed to list Drive files: {str(e)}")
        return []
