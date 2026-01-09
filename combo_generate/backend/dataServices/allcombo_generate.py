from traceback import print_tb
from dataServices.comboResult_work import comboResultWork
import os
from utils.logger import get_logger

class allComboGenerate:
    def __init__(self, combo_result_obj : comboResultWork):
        self.combo_result_obj = combo_result_obj
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')
        
        

    def _prepareToGenerate_all_combo(self,selected_combo_list):
        
        regenerate_combo_list = []
        for request_combo_name in selected_combo_list:
            
            for cur_obj in self.combo_result_obj.all_combo_data:
                if cur_obj.combo_name == request_combo_name:
                    regenerate_combo_list.append(
                        {"combo_file_name": cur_obj.combo_name,
                        "sig_list": [sig_obj.sig_name for sig_obj in cur_obj.sig_list]}
                        )

        return regenerate_combo_list