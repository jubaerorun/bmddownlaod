import os
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from config import Config

SCOPES = ['https://www.googleapis.com/auth/drive.file']

class GoogleDriveUploader:
    
    def __init__(self):
        self.creds = None
        self.service = None
        self.authenticate()
    
    def authenticate(self):
        """Authenticate with Google Drive API"""
        if os.path.exists(Config.GOOGLE_TOKEN_FILE):
            with open(Config.GOOGLE_TOKEN_FILE, 'rb') as token:
                self.creds = pickle.load(token)
        
        # If credentials are invalid or don't exist
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if os.path.exists(Config.GOOGLE_CREDENTIALS_FILE):
                    flow = InstalledAppFlow.from_client_secrets_file(
                        Config.GOOGLE_CREDENTIALS_FILE, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                else:
                    print("Google credentials file not found. Please add credentials.json")
                    return False
            
            # Save credentials
            with open(Config.GOOGLE_TOKEN_FILE, 'wb') as token:
                pickle.dump(self.creds, token)
        
        self.service = build('drive', 'v3', credentials=self.creds)
        return True
    
    def upload_file(self, file_path, folder_id=None):
        """Upload file to Google Drive"""
        if not self.service:
            print("Google Drive service not initialized")
            return None
        
        try:
            file_name = os.path.basename(file_path)
            
            file_metadata = {
                'name': file_name
            }
            
            if folder_id:
                file_metadata['parents'] = [folder_id]
            elif Config.GOOGLE_DRIVE_FOLDER_ID:
                file_metadata['parents'] = [Config.GOOGLE_DRIVE_FOLDER_ID]
            
            media = MediaFileUpload(file_path, resumable=True)
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink'
            ).execute()
            
            print(f"File uploaded successfully: {file.get('name')}")
            print(f"File ID: {file.get('id')}")
            print(f"Web View Link: {file.get('webViewLink')}")
            
            return file.get('id')
            
        except Exception as e:
            print(f"Error uploading file: {str(e)}")
            return None
    
    def create_folder(self, folder_name, parent_folder_id=None):
        """Create folder in Google Drive"""
        if not self.service:
            return None
        
        try:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            
            if parent_folder_id:
                file_metadata['parents'] = [parent_folder_id]
            
            folder = self.service.files().create(
                body=file_metadata,
                fields='id'
            ).execute()
            
            print(f"Folder created: {folder_name} (ID: {folder.get('id')})")
            return folder.get('id')
            
        except Exception as e:
            print(f"Error creating folder: {str(e)}")
            return None
    
    def list_files(self, folder_id=None):
        """List files in Google Drive"""
        if not self.service:
            return []
        
        try:
            query = ""
            if folder_id:
                query = f"'{folder_id}' in parents"
            
            results = self.service.files().list(
                q=query,
                pageSize=100,
                fields="files(id, name, createdTime, size)"
            ).execute()
            
            return results.get('files', [])
            
        except Exception as e:
            print(f"Error listing files: {str(e)}")
            return []