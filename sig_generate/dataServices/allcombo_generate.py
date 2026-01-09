
from dataServices.combo_work import comboWork
from dataServices.n3Result_work import n3_resultWork
class allComboGenerate:
    def __init__(self,n3_result_obj : n3_resultWork, combo_work_obj : comboWork):
        self.combo_work_obj = combo_work_obj
        self.n3_result_obj = n3_result_obj
        

    def _start_regenrate_all_combo(self,request_combo_list):
        
        print("#########################")
        print("request_combo_list : ",request_combo_list)
        print("#########################")
        
        for cur_requestCombo_obj in request_combo_list:
            

            try:
                sig_generate_result = self.combo_work_obj._create_sigFiles(
                    file_Name=cur_requestCombo_obj.combo_file_name,
                    n3_df_obj=self.n3_result_obj,
                    sig_list=cur_requestCombo_obj.sig_list
                )
            except Exception as e:
                print("Error in sig generation : ",e)
                continue

        return True
        
            

