from services.bucket_service import bucketService
from services.localLoading_service import localLoadingService
import pandas as pd
import os
from utils.logger import get_logger
from utils import utils
from schemas import combo_data

class comboResultWork:
    
    def __init__(self):
        self.bucket_name = "ths_lottery_data"
        self.folder_name = "generated_combos"
        self.credential_path = r"credentials/service_account.json"
        
        self.storage_client = None
        self.bucket = None

        self.all_combo_data = []
        self.init_year = 2014 #1969 #2000


        self.bucket_service_obj = bucketService()
        self.localLoadingService_obj = localLoadingService()

        self.run_mode = os.getenv("RUN_MODE")
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')


    def load_Allcombo_data(self):
        if self.run_mode == "local":
            self.load_Allcombo_data_fromLocal()
        else:
            self.load_Allcombo_data_GCPbucket()


    def update_GeneratedComboData(self,combo_file_name):
        if self.run_mode == "local":
            self.read_only_generated_comboData_fromLocal(combo_file_name)
        else:
            self.logger.debug("update_GeneratedComboData: GCP mode is not set")
    


    def load_Allcombo_data_GCPbucket(self):
       
        if self.bucket_service_obj.authorize_bucket():
            success = self.bucket_service_obj.read_allCombo_data_concurrent()
            if success:
                self.all_combo_data = self.bucket_service_obj.combos_data
                self.logger.debug("load_Allcombo_data_GCPbucket: ")
            else:
                self.logger.debug("Failed to read all combo data")
                return

    def load_Allcombo_data_fromLocal(self):
        
        if self.localLoadingService_obj.read_allCombo_data_concurrent():
            self.all_combo_data = self.localLoadingService_obj.combos_data
            self.logger.debug("load_Allcombo_data_fromLocal: {}".format(len(self.all_combo_data)))
        else:
            self.logger.debug("Failed to read all combo data from local")
            return

    
    def read_only_generated_comboData_fromLocal(self,combo_name):
       
        if self.localLoadingService_obj.read_only_generate_combo_data(combo_name):
            self.all_combo_data = self.localLoadingService_obj.combos_data
            self.logger.debug("read_only_generated_comboData_fromLocal: ")
        else:
            self.logger.debug("Failed to read generated combo data from local")
            return  



    def get_combo_nameList(self):
        temp_list = []
        for combo_obj in self.all_combo_data:
            temp_list.append(combo_obj.combo_name)
        return temp_list


    def get_subCombo_data(self,start_year,start_week,end_year,end_week, combo_df : pd.DataFrame):
        
        # including end_year and including week-0
        end_year = end_year + 1
        start_week = start_week - 1 # to include start week

        combo_df_arr = combo_df.to_numpy()        
        sub_combo_result = combo_df_arr[start_week:end_week,start_year-self.init_year:end_year-self.init_year]
  
        # print("sub_combo_result : ",sub_combo_result)
        return sub_combo_result 



    def update_withActual_result(self,searchResponse_obj_list : list,start_year,start_week):
            # fount one
            for cur_found_obj in searchResponse_obj_list:
                #print("cur_found_list : ",cur_found_obj)

                # update each location
                for i in range(len(cur_found_obj.search_points)):
                    cur_found_obj.search_points[i].year_index = cur_found_obj.search_points[i].year_index + start_year
                    cur_found_obj.search_points[i].row = cur_found_obj.search_points[i].row + start_week
                    cur_found_obj.search_points[i].week_index = self.get_element_by_index(cur_found_obj.search_points[i].row)


            return searchResponse_obj_list



    def get_element_by_index(self,index):
        elements = [
            "Prev-13", "Prev-14", "Prev-15", "Prev-16", "Prev-17", "Prev-18", "Prev-19", "Prev-20", "Prev-21", "Prev-22", "Prev-23", "Prev-24",
            "Curr-1", "Curr-2", "Curr-3", "Curr-4", "Curr-5", "Curr-6", "Curr-7", "Curr-8", "Curr-9", "Curr-10", "Curr-11", "Curr-12",
            "Curr-13", "Curr-14", "Curr-15", "Curr-16", "Curr-17", "Curr-18", "Curr-19", "Curr-20", "Curr-21", "Curr-22", "Curr-23", "Curr-24",
            "Next-1", "Next-2", "Next-3", "Next-4", "Next-5", "Next-6", "Next-7", "Next-8", "Next-9", "Next-10", "Next-11", "Next-12"
        ]
        return elements[index - 1] # since array index start from 0




    
    def filter_combo_data(self,combo_name_list : list):
        # Filter combo base on comboNumberList
        filtered_combo_list = []
        for combo_data in self.all_combo_data:
            digit_count,_,_ = utils.get_magnituesFromFileName(combo_data.combo_name)
            selected_combo_digit = [ x.split("#")[0] for x in combo_name_list]
            if digit_count in selected_combo_digit:
                filtered_combo_list.append(combo_data)

        return filtered_combo_list


    def filter_sig_data(self,current_combo_data : combo_data, signature : str):

        if len(signature) == 0:
            return current_combo_data

        temp_combo = current_combo_data
        temp_sig_list = []
    
        for sig_data in current_combo_data.sig_list:
            if utils.is_columnwise_match(sigfile_name=sig_data.sig_name.split("#")[1],signature=signature):
                temp_sig_list.append(sig_data)

    
        temp_combo.sig_list = temp_sig_list
        return temp_combo


                
            
            

        
        



    

