from dataServices.combo_work import comboWork
combow = comboWork()

combow._load_combo_list()
print(combow.combo_list)

"""
"""
from dataServices.n3Result_work import n3_resultWork
n3_result_obj = n3_resultWork()
n3_result_obj._load_n3_result()
print(n3_result_obj.n3_df.head())
print(n3_result_obj.n3_df.shape)



file_name = "3#combo_3#2_1#2_2"
sig_list = ["sig#000_0001_001","sig#000_1001_001"]
result_combo_dict = combow._create_comboFile(file_Name=file_name,
                        n3_df_obj=n3_result_obj,sig_list=sig_list)

print(result_combo_dict)