import os
from schemas import pattern_search_data
from utils import combo_utils
from utils.logger import get_logger
import pandas as pd
from utils import utils

class PatternSearch:
    def __init__(self):
        self.sig_patterns = {}
        self.logger  = get_logger(production=os.getenv('ENV') == 'prod')
        self.n3_result = None


    def load_sig_patterns(self,_combo_sig_list: list,sub_n3_result: pd.DataFrame):

        self.n3_result = sub_n3_result

        for cur_sig in _combo_sig_list:
            cur_sig_name = cur_sig.split("#")[1]
            cur_sig_key = cur_sig_name.split("_")[0]
            later_parts = cur_sig_name.split("_")[1:]
            later_parts_str = "_".join(later_parts)

            if cur_sig_key in self.sig_patterns.keys():

                self.sig_patterns[cur_sig_key].add(later_parts_str)

            else:
                self.sig_patterns[cur_sig_key] = set()


        self.logger.debug(f"Loaded sig patterns: {self.sig_patterns}")
            

  

    def get_pattern_search_data(self, pattern_search_data: pattern_search_data,
                                    combo_file_name: str):

        new_digit_count, new_combo_name,new_magnitudes = utils.get_magnituesFromFileName(file_name=combo_file_name)

      

        combo_str_list = []

        for cur_pattern_obj in pattern_search_data.selected_pattern_list:
            p_value = cur_pattern_obj.value
            p_row = cur_pattern_obj.row
            p_col = cur_pattern_obj.col

            self.logger.debug(f"p_value : {p_value}")
            self.logger.debug(f"p_n3_result : {self.n3_result[p_row,p_col]}")

            num_later_parts_str = ""
            for cur_m in new_magnitudes:
                new_x =  p_row - cur_m[1]
                new_y =  p_col - cur_m[0]
                secondary_value = self.n3_result[new_x,new_y]
                num_later_parts_str = num_later_parts_str+"_"+secondary_value

                
                p_row = new_x
                p_col = new_y
            
            num_later_parts_str = num_later_parts_str[1:]
            num_later_parts_str = f"{p_value}_{num_later_parts_str}"
            self.logger.debug(f"num_later_parts_str : {num_later_parts_str}")

            combo_str_list.append(num_later_parts_str)


        result_dict = {}
        for sig_key, sig_list in self.sig_patterns.items():
            result_sig_list = []
            for cur_sig_str in sig_list:
                
                result_str = ""
                cur_process_sig_str = f"{sig_key}_{cur_sig_str}"

                for cur_combo_str in combo_str_list:

                    

                    combo_result = self.sum_Baseon_sigStrt_str(sig_str=cur_process_sig_str,num_str=cur_combo_str)
                    log_str = f"sig_key : {sig_key} | cur_sig_str : {cur_process_sig_str} | cur_combo_str : {cur_combo_str} | combo_result : {combo_result}"
                    self.logger.debug(log_str)
                    result_str = result_str + str(combo_result)
                    # print(cur_combo_str)
                    # print(cur_sig_str)

                
                str_key = f"{cur_sig_str}_{sig_key}"
                result_sig_list.append({str_key: result_str})

            result_dict[sig_key] = result_sig_list
        
        
        self.logger.debug(f"result_dict : {result_dict}")
        #print("####")

        return result_dict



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
    








                

            


                        
