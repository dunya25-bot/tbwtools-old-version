import pandas as pd
import os
from utils.decorators import log_time
from utils.logger import get_logger


class localLoadingService:
    def __init__(self) -> None:
        self.base_folder = "generated_combos"
        # Create the base folder if it doesn't exist
        if not os.path.exists(self.base_folder):
            os.makedirs(self.base_folder)

        self.logger = get_logger(production=os.getenv('ENV') == 'prod')
        self.combos_data = None

    @log_time
    def create_folder(self, folder_name_to_create: str):
        """
        Creates a folder within the base folder on the local file system.

        Args:
            folder_name_to_create (str): The name of the folder to create
                                         (e.g., "2#combo_1#1_2").
        Returns:
            bool: True if the operation was successful, False otherwise.
        """
        folder_path = os.path.join(self.base_folder, folder_name_to_create)
        try:
            os.makedirs(folder_path, exist_ok=True)
            self.logger.info(f"Folder '{folder_name_to_create}' created successfully at '{folder_path}'.")
            return True
        except Exception as e:
            self.logger.error(f"Failed to create folder '{folder_name_to_create}': {str(e)}")
            return False


    def write_csv_file(self, df: pd.DataFrame, folder_path: str, file_name: str):
        """
        Writes a Pandas DataFrame to a CSV file in the specified folder
        on the local file system.

        Args:
            df (pd.DataFrame): The Pandas DataFrame to write.
            folder_path (str): The name of the sub-folder within 'generated_combos'
                                (e.g., "2#combo_1#1_2").
            file_name (str): The name of the CSV file (e.g., "sig#011_011.csv").
        Returns:
            bool: True if the file was written successfully, False otherwise.
        """
        full_folder_path = os.path.join(self.base_folder, folder_path)
        # Ensure the directory exists
        os.makedirs(full_folder_path, exist_ok=True)

        file_path = os.path.join(full_folder_path, file_name)

        try:
            # Write DataFrame to CSV
            df.to_csv(file_path, index=False)
            self.logger.info(f"File '{file_name}' successfully written to {file_path}")
            return True
        except Exception as e:
            self.logger.error(f"Failed to write CSV file '{file_name}' to folder '{folder_path}': {str(e)}")
            return False



    @log_time
    def _load_all_comboAndSig_data(self):
        all_file_paths = []
        try:
            for root, dirs, files in os.walk(self.base_folder):
                for file in files:
                    if file.endswith('.csv'):
                        # We need to reconstruct the path parts similar to the GCS version
                        # base_folder / sub_folder / file_name
                        relative_path = os.path.relpath(root, self.base_folder)
                        if relative_path == '.': # file is in base_folder
                            # This case might not match the GCS logic which expects 3 parts
                            continue
                        parts = [self.base_folder, relative_path, file]
                        all_file_paths.append(parts)

        except Exception as e:
            self.logger.error(f"Failed to get all combo files names: {str(e)}")
            return []

        return all_file_paths