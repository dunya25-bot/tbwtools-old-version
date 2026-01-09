import pandas as pd
from google.cloud import storage
from google.oauth2 import service_account
from utils.decorators import log_time
from utils.logger import get_logger
import os


class bucketService:
    def __init__(self) -> None:
        self.bucket_name = "ths_lottery_data"
        self.folder_name = "generated_combos"
        self.credential_path = r"credentials/service_account.json"
        
        self.storage_client = None
        self.bucket = None
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')

        self.combos_data = None
    
    @log_time
    def authorize_bucket(self):
        """Authorize and initialize the GCS client and bucket."""
        try:
            credentials = service_account.Credentials.from_service_account_file(
                self.credential_path
            )
            self.storage_client = storage.Client(credentials=credentials)
            self.bucket = self.storage_client.bucket(self.bucket_name)
            return True
        except Exception as e:
            self.logger.error(f"Failed to authorize GCS: {str(e)}")
            return False

    @log_time
    def create_folder(self, folder_name_to_create: str):
        """
        Creates a 'folder' within the base folder in the GCS bucket.
        In GCS, folders are implicitly created by blob paths.
        This method explicitly creates an empty placeholder blob
        to make the folder visible in the GCS console if no files exist yet.

        Args:
            folder_name_to_create (str): The name of the folder to create
                                         (e.g., "2#combo_1#1_2").
        Returns:
            bool: True if the operation was successful, False otherwise.
        """
        if not self.bucket:
            self.logger.warning("Bucket not authorized. Please run authorize_bucket first.")
            return False

        # Construct the full path for the "folder" placeholder blob
        folder_blob_name = f"{self.folder_name}/{folder_name_to_create}/"
        try:
            blob = self.bucket.blob(folder_blob_name)
            # Upload an empty string to create the placeholder
            blob.upload_from_string('')
            self.logger.info(f"Folder '{folder_name_to_create}' (blob: {folder_blob_name}) created successfully.")
            return True
        except Exception as e:
            self.logger.error(f"Failed to create folder '{folder_name_to_create}': {str(e)}")
            return False


    @log_time
    def write_csv_file(self, df: pd.DataFrame, folder_path: str, file_name: str):
        """
        Writes a Pandas DataFrame to a CSV file in the specified folder
        within the GCS bucket.

        Args:
            df (pd.DataFrame): The Pandas DataFrame to write.
            folder_path (str): The name of the sub-folder within 'generated_combos'
                                (e.g., "2#combo_1#1_2").
            file_name (str): The name of the CSV file (e.g., "sig#011_011.csv").
        Returns:
            bool: True if the file was written successfully, False otherwise.
        """
        if not self.bucket:
            self.logger.warning("Bucket not authorized. Please run authorize_bucket first.")
            return False

        # Construct the full blob path including the base folder and dynamic folder
        blob_path = f"{self.folder_name}/{folder_path}/{file_name}"

        try:
            # Convert DataFrame to CSV string in memory
            csv_data = df.to_csv(index=False) # Set index=False to not write DataFrame index

            # Get the blob object
            blob = self.bucket.blob(blob_path)

            # Upload the CSV string
            blob.upload_from_string(csv_data, content_type='text/csv')
            self.logger.info(f"File '{file_name}' successfully written to gs://{self.bucket_name}/{blob_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to write CSV file '{file_name}' to folder '{folder_path}': {str(e)}")
            return False

    
    @log_time
    def _load_all_comboAndSig_data(self):
        all_file_names= []
        try:
            
            
            blobs = self.storage_client.list_blobs(self.bucket_name, prefix=f"{self.folder_name}/")
            
            # Filter out directories and get relevant parts
            file_blobs = []
            for blob in blobs:
                if not blob.name.endswith('/'):
                    parts = blob.name.split('/')
                    if len(parts) == 3:
                        all_file_names.append(parts)
                        


        except Exception as e:
            self.logger.error(f"Failed to get all combo files names: {str(e)}")
            return []

        
        return all_file_names



    