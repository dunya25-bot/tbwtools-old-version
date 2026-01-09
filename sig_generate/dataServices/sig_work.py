from utils.excel_work import excelWork
import pandas as pd
import numpy as np
import time
import os
from services.bucket_service import bucketService
from services.localLoading_service import localLoadingService
from utils.logger import get_logger

class sigWork:
    
    def __init__(self,run_mode : str ,local_loading_service_obj : localLoadingService,bucket_service_obj : bucketService,fullCombo_name : str):
        self.run_mode = run_mode
        self.local_loading_service_obj = local_loading_service_obj
        self.bucket_service_obj = bucket_service_obj
        self.fullCombo_name = fullCombo_name
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')



    def _generate_sig_fromN3(self,n3_df : pd.DataFrame, magnitudes : list ,sig_list : list):
        
        #print("n3_df : ",n3_df.head())
        sub_arr = n3_df.to_numpy()
        row, col  = sub_arr.shape
        combo_sig_result = {}

        for cur_sig_str in sig_list:
            cur_sig = cur_sig_str.split("#")[1]
            cur_sig_result = np.empty((row, col), dtype=object)

            for j in range(col):

                for i in range(row):
                    primary_num = sub_arr[i,j]
                    #print(f"{j} ,{i}")
                    cur_sig_result[i,j] = "-"

                    if primary_num == "---":
                        continue
                        
                    #print("primary_num : ",primary_num, end="\t")
                    #print((i,j))

                    process_str = primary_num
                    jdx,idx = j , i

                    for cur_m in magnitudes:
                        new_x =  idx - cur_m[1]
                        new_y =  jdx - cur_m[0]
                        

                        if new_y >= col:
                            new_y = col - new_y + 1

                        elif new_y < 0:
                            new_y = col + new_y


                        
                        if new_x >= row:
                            new_x = row - new_x + 1

                        elif new_x < 0:
                            new_x = row + new_x
                        
                        #print(f"{new_x},{new_y} : {sub_arr[new_x,new_y]}")
                        if (new_y >=  0 and new_y < col)  and (new_x >=  0 and new_x < row):
                            next_num = sub_arr[new_x,new_y]
                            

                            if next_num == "---":
                                continue
                            #else:
                            #    print(new_x,new_y,next_num)
                        
                            
                            process_str  = next_num+"_"+process_str # accroding to magnitudes order
                            jdx, idx = new_y, new_x


                    if len(process_str) != len(cur_sig):
                        continue
                    
                    else:
                        
                        combo_result = self.sum_Baseon_sigStrt_str(sig_str=cur_sig,num_str=process_str)
                        cur_sig_result[i,j] = combo_result
                        #print(f"{process_str} | {cur_sig} = {combo_result}")
                    

            combo_sig_result[cur_sig_str] = cur_sig_result

        return combo_sig_result






    def sum_Baseon_sigStrt_str(self,sig_str, num_str):
        # num_str = 123_456, sig_str = 100_001
        # return 1+6 = 7

        sig_parts = sig_str.split('_')
        num_parts = num_str.split('_')
        
        total = 0
        for sig, num in zip(sig_parts, num_parts):
            for s_digit, n_digit in zip(sig, num):
                if s_digit == '1':
                    total += int(n_digit)
        return total%10
    




    def _write_generated_n3_Sigs(self,years_index : list ,week_index : list ,generated_combo_sigs : dict):
        
        for key, items in generated_combo_sigs.items():
     
            write_df = pd.DataFrame(items,columns=years_index,index=week_index)
            
        
            sig_file_name = f"{key}.csv"

            if self.run_mode == "local":
                self.local_loading_service_obj.write_csv_file(write_df,self.fullCombo_name,sig_file_name)
            else:
                self.bucket_service_obj.write_csv_file(write_df,self.fullCombo_name,sig_file_name)


        