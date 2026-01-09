import pandas as pd
from google.cloud import storage
from google.oauth2 import service_account
import os
import io
from schemas import combo_data, sig_data
from concurrent.futures import ThreadPoolExecutor
from utils.decorators import log_time
from utils.logger import get_logger


class bucketService:
    def __init__(self) -> None:
        self.bucket_name = "ths_lottery_data"
        self.folder_name = "generated_combos"
        self.credential_path = r"credentials/service_account.json"
        
        self.storage_client = None
        self.bucket = None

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
            print(f"Failed to authorize GCS: {str(e)}")
            return False

    @log_time
    def read_allCombo_data_concurrent(self):
        
        try:
            self.combos_data = []
            combo_map = {}
            
            blobs = self.storage_client.list_blobs(self.bucket_name, prefix=f"{self.folder_name}/")
            
            # Filter out directories and get relevant parts
            file_blobs = []
            for blob in blobs:
                if not blob.name.endswith('/'):
                    parts = blob.name.split('/')
                    if len(parts) >= 3:
                        file_blobs.append((blob, parts[1], os.path.splitext(parts[-1])[0]))
            
            def process_blob(blob_info):
                blob, combo_name, sig_name = blob_info
                try:
                    blob_content = blob.download_as_text()
                    df = pd.read_csv(io.StringIO(blob_content), dtype=str)
                    return combo_name, sig_name, df
                except Exception as e:
                    print(f"Error processing {blob.name}: {e}")
                    return None

            # Use ThreadPoolExecutor for concurrent processing
            # Adjust max_workers based on your system's capabilities and network bandwidth
            # A good starting point is often 2x the number of CPU cores, but for I/O bound tasks,
            # you can go higher.
            with ThreadPoolExecutor(max_workers=64) as executor: # Experiment with max_workers
                results = executor.map(process_blob, file_blobs)
            
            for result in results:
                if result:
                    combo_name, sig_name, df = result
                    
                    
                    
                    #print("####################")
                    #print(df.head())
                    #print("####################")
                    if combo_name not in combo_map:
                        combo_obj = combo_data(combo_name=combo_name, sig_list=[])
                        combo_map[combo_name] = combo_obj
                        self.combos_data.append(combo_obj)
                    else:
                        combo_obj = combo_map[combo_name]
                    
                    sig_obj = sig_data(sig_name=sig_name, sig_df=df)
                    combo_obj.sig_list.append(sig_obj)
                    
            
            return True
        except Exception as e:
            print(f"Failed to update combo files list: {str(e)}")
            return False