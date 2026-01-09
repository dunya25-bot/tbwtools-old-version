import pandas as pd
import gspread
from gspread_dataframe import set_with_dataframe,get_as_dataframe
from google.oauth2.service_account import Credentials
from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive
from googleapiclient.discovery import build

class excelWork():
    def __init__(self,credential_path) -> None:

        self.drive_credentials = None
        self.google_sheet = None
        self.google_workSheet = None
        self.cur_googleSheet = None

        scopes = ['https://www.googleapis.com/auth/spreadsheets',
          'https://www.googleapis.com/auth/drive']

        self.drive_credentials = Credentials.from_service_account_file(credential_path, scopes=scopes)
 

    def authorize_excelFile(self,excel_file_ID):
        gc = gspread.authorize(self.drive_credentials)
        sheets_service = build('sheets', 'v4', credentials=self.drive_credentials)
        # open a google sheet
        
        try:
            self.google_sheet = gc.open_by_key(excel_file_ID)
            self.google_workSheet =  sheets_service.spreadsheets().get(spreadsheetId=excel_file_ID).execute()
            
        except gspread.exceptions.WorksheetNotFound:
            return False
        
        return True
    


    def create_excelSheet(self,google_sheet_name):
            try:
                self.cur_googleSheet= self.google_sheet.add_worksheet(title=google_sheet_name, rows="100", cols="20")
            except:
                print("++++ Please authorize the Excelfile first : authorize_excelFile +++")
    
    
    def create_excelFile(self,drive_folder_id,google_sheet_name):
        # Build Drive API
        drive_service = build('drive', 'v3', credentials=self.drive_credentials)

        # Create the file in the folder
        file_metadata = {
            'name': google_sheet_name,
            'mimeType': 'application/vnd.google-apps.spreadsheet',
            'parents': [drive_folder_id] if drive_folder_id else []
        }

        file = drive_service.files().create(body=file_metadata, fields='id').execute()
        spreadsheet_id = file.get('id')

        # Build Sheets API to fetch sheet ID
        sheets_service = build('sheets', 'v4', credentials=self.drive_credentials)
        self.google_workSheet = sheets_service.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
        return spreadsheet_id


    def get_sheetslist(self):
       # Extract sheet names
        sheet_names = [sheet['properties']['title'] for sheet in self.google_workSheet['sheets']]
        return sheet_names



    def updateData_toSheet(self,result_df : pd.DataFrame):
        set_with_dataframe(worksheet=self.cur_googleSheet, dataframe=result_df, include_index=True,include_column_header=True)



    def get_dfFromSheet(self,sheet_name):
        # Get all values as raw strings
        self.cur_googleSheet =  self.google_sheet.worksheet(sheet_name)
        data = self.cur_googleSheet.get_all_values()

        # Convert to DataFrame
        # Assumes first row is the header
        result_df = pd.DataFrame(data[1:], columns=data[0])
        return result_df
        



    def get_filelist(self,drive_folder_id):
        drive_service = build('drive', 'v3', credentials=self.drive_credentials)
        
        query = f"'{drive_folder_id}' in parents and trashed = false"
        results = drive_service.files().list(
            q=query,
            pageSize=1000,
            fields="files(id, name, mimeType)"
        ).execute()
        
        files = results.get('files', [])
        return files
