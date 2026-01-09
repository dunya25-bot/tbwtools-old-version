import pandas as pd
import os
from schemas import combo_data, sig_data
from concurrent.futures import ThreadPoolExecutor
from utils.decorators import log_time
from utils.logger import get_logger

class localLoadingService:
    def __init__(self) -> None:
        # This path corresponds to the volume mount in docker-compose.yml
        self.base_path = "/app/generated_combos"
        self.combos_data = []

    @log_time
    def read_allCombo_data_concurrent(self):
        """Read all combo data from the local filesystem concurrently."""

        logger = get_logger(production=os.getenv('ENV') == 'prod')
        logger.debug("Starting to read all combo data concurrently")
        try:
            if not os.path.isdir(self.base_path):
                logger = get_logger(production=os.getenv('ENV') == 'prod')
                logger.warning(f"Directory not found: {self.base_path}")
                return False

            
            combo_map = {}
            
            file_paths = []
            # Walk through the directory structure
            for dirpath, _, filenames in os.walk(self.base_path):
                for filename in filenames:
                    if filename.endswith('.csv'):
                        # Example path: /app/generated_combos/tt/test_1.csv
                        # parts -> ['', 'app', 'generated_combos', 'tt']
                        parts = dirpath.split(os.sep)
                        if len(parts) >= 4: # Ensure we have combo_name
                            combo_name = parts[-1]
                            sig_name = os.path.splitext(filename)[0]
                            full_path = os.path.join(dirpath, filename)
                            file_paths.append((full_path, combo_name, sig_name))

            def process_file(file_info):
                full_path, combo_name, sig_name = file_info
                try:
                    df = pd.read_csv(full_path, dtype=str)
                    return combo_name, sig_name, df
                except Exception as e:
                    print(f"Error processing {full_path}: {e}")
                    return None

            # Use ThreadPoolExecutor for concurrent processing
            with ThreadPoolExecutor(max_workers=128) as executor:
                results = executor.map(process_file, file_paths)
            
            for result in results:
                if result:
                    combo_name, sig_name, df = result
                    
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
            logger = get_logger(production=os.getenv('ENV') == 'prod')
            logger.error(f"Failed to read combo files from local storage: {str(e)}", exc_info=True)
            return False



    @log_time
    def read_only_generate_combo_data(self, combo_name):
        """Read all sig files for a specific combo_name and append to self.combos_data."""
        try:
        
                
            combo_path = os.path.join(self.base_path, combo_name)
            if not os.path.isdir(combo_path):
                logger = get_logger(production=os.getenv('ENV') == 'prod')
                logger.warning(f"Directory not found: {combo_path}")
                return False

            file_paths = []
            
            # Find all sig files for the given combo_name
            for filename in os.listdir(combo_path):
                if filename.endswith('.csv'):
                    sig_name = os.path.splitext(filename)[0]
                    full_path = os.path.join(combo_path, filename)
                    file_paths.append((full_path, combo_name, sig_name))
            
            if not file_paths:
                logger = get_logger(production=os.getenv('ENV') == 'prod')
                logger.warning(f"No CSV files found in {combo_path}")
                return False
                
            def process_file(file_info):
                full_path, combo_name, sig_name = file_info
                try:
                    df = pd.read_csv(full_path, dtype=str)
                    return combo_name, sig_name, df
                except Exception as e:
                    print(f"Error processing {full_path}: {e}")
                    return None

            # Process files
            results = []
            with ThreadPoolExecutor(max_workers=128) as executor:
                future_to_file = {executor.submit(process_file, file_info): file_info for file_info in file_paths}
                for future in future_to_file:
                    result = future.result()
                    if result:
                        results.append(result)
            
            
            # Find or create the combo object
            combo_obj = None
            for combo in self.combos_data:
                if combo.combo_name == combo_name:
                    combo_obj = combo
                    break
            
            # Create new combo if it doesn't exist
            if combo_obj is None:
                combo_obj = combo_data(combo_name=combo_name, sig_list=[])
                self.combos_data.append(combo_obj)
            
            # Get existing sig names for this combo
            existing_sig_names = {sig.sig_name for sig in combo_obj.sig_list}
            
            # Add new sigs
            for result in results:
                current_combo_name, sig_name, df = result
                if sig_name not in existing_sig_names:
                    sig_obj = sig_data(sig_name=sig_name, sig_df=df)
                    combo_obj.sig_list.append(sig_obj)
                    existing_sig_names.add(sig_name)
            


            
        except Exception as e:
            logger = get_logger(production=os.getenv('ENV') == 'prod')
            logger.error(f"Failed to read combo files from local storage: {str(e)}", exc_info=True)
            return False