from utils.excel_work import excelWork
from schemas.models.combo_m import ComboM,SigM
from dataServices.sig_work import sigWork
from dataServices.n3Result_work import n3_resultWork
from services.bucket_service import bucketService
from services.localLoading_service import localLoadingService
import pandas as pd
import os
from utils import utils
from utils.logger import get_logger


class  comboWork:
    
    def __init__(self):
        self.combo_fileName_list = []
        self.run_mode = os.getenv("RUN_MODE")
        self.bucket_service_obj = bucketService()
        self.local_loading_service_obj = localLoadingService()
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')
 


    def _load_combo_fileName_list(self):
        if self.run_mode == "local":
            self._load_combo_fileName_list_fromLocal()
        else:
            self._load_combo_fileName_list_GCPbucket()

    def _load_combo_fileName_list_GCPbucket(self):
        
        self.bucket_service_obj.authorize_bucket()
        temp_combo_dict = {}
        if self.bucket_service_obj.authorize_bucket():
            temp_data = self.bucket_service_obj._load_all_comboAndSig_data()

            # make combo_name and sig_name into dict
            for cur_temp  in temp_data:
                combo_full_name = cur_temp[1]
                sig_file_name = cur_temp[2]
                if combo_full_name in temp_combo_dict.keys():
                    temp_combo_dict[combo_full_name].append(sig_file_name)
                else:
                    temp_combo_dict[combo_full_name] = [sig_file_name]



        # make objects from dict
        for combo_filename,sig_list in temp_combo_dict.items():
            combo_obj = ComboM()

            digit_count,combo_name,magnitudes  = utils.get_magnituesFromFileName(file_name=combo_filename)
            combo_obj.digits_num = digit_count
            combo_obj.name = combo_name
            combo_obj.file_id = combo_name.split("_")[1]
            combo_obj.full_name = combo_filename
            combo_obj.magnitude = magnitudes
            

            for cur_sig_file_name in sig_list:
                
                sig_df = pd.DataFrame() # Don't need to load data from  sig file
                sigM_obj = SigM(sig_name=cur_sig_file_name,
                                                sig_df=sig_df)
                combo_obj.sig_list.append(sigM_obj)
 
            self.combo_fileName_list.append(combo_obj)
    

    def _load_combo_fileName_list_fromLocal(self):
        

        temp_combo_dict = {}
        temp_data = self.local_loading_service_obj._load_all_comboAndSig_data()

        # make combo_name and sig_name into dict
        # temp_data is expected to be in format: [base_folder, combo_full_name, sig_file_name]
        for cur_temp in temp_data:
            combo_full_name = cur_temp[1]
            sig_file_name = cur_temp[2]
            if combo_full_name in temp_combo_dict:
                temp_combo_dict[combo_full_name].append(sig_file_name)
            else:
                temp_combo_dict[combo_full_name] = [sig_file_name]

        # make objects from dict
        self.combo_fileName_list.clear() # Clear the list before populating
        for combo_filename, sig_list in temp_combo_dict.items():
            combo_obj = ComboM()

            digit_count, combo_name, magnitudes = utils.get_magnituesFromFileName(file_name=combo_filename)
            combo_obj.digits_num = digit_count
            combo_obj.name = combo_name
            combo_obj.file_id = combo_name.split("_")[1]
            combo_obj.full_name = combo_filename
            combo_obj.magnitude = magnitudes

            for cur_sig_file_name in sig_list:
                sig_df = pd.DataFrame()  # Don't need to load data from sig file
                sigM_obj = SigM(sig_name=cur_sig_file_name,
                                sig_df=sig_df)
                combo_obj.sig_list.append(sigM_obj)

            self.combo_fileName_list.append(combo_obj) 

        self.logger.debug("_load_combo_fileName_list_fromLocal: {}".format(len(self.combo_fileName_list)))


    def _create_comboFolder(self,file_Name : str):

        ## Check combo digit and magnitude already exist in system.
        ComboFile_ID = utils.check_newfile_alreadyExist(combo_NameList=self.combo_fileName_list, new_file_Name=file_Name)
        ComboFile_ID = int(ComboFile_ID)


        if ComboFile_ID != 0:
            # if combo already exist, then increment the file id
            #ComboFile_ID = ComboFile_ID + 1
            self.logger.info(f".......{file_Name} is already exist.......")
            return False
        else:
            self.logger.info(f".......{file_Name} is not already exist and creating folder {ComboFile_ID}.......")
        
        if self.run_mode == "local":
            return self.local_loading_service_obj.create_folder(folder_name_to_create=file_Name)
        else:
            return self.bucket_service_obj.create_folder(folder_name_to_create=file_Name)


       


        

    def _create_sigFiles(self,file_Name : str, n3_df_obj : n3_resultWork, sig_list : list):

        new_digit_count, new_combo_name,new_magnitudes = utils.get_magnituesFromFileName(file_name=file_Name)


        sigWork_obj = sigWork(run_mode=self.run_mode,
                              local_loading_service_obj=self.local_loading_service_obj,
                              bucket_service_obj=self.bucket_service_obj,fullCombo_name=file_Name)

        result_combo_dict = sigWork_obj._generate_sig_fromN3(magnitudes=new_magnitudes,
                                                             n3_df=n3_df_obj.n3_df,
                                                             sig_list=sig_list)

        sigWork_obj._write_generated_n3_Sigs(years_index=n3_df_obj.years_index,
                                             week_index=n3_df_obj.week_index,
                                             generated_combo_sigs=result_combo_dict)

        
        return True

        
        
        







        
