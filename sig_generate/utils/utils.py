
from schemas.models.combo_m import ComboM
from typing import List


def get_magnituesFromFileName(file_name:str):
    temps = file_name.split("#")
    digit_count = temps[0]
    combo_name =  temps[1]
    magnitudes  = []
    for cur_m in temps[2:]:
        temp = [int(x) for x in cur_m.split("_") ]
        magnitudes.append(temp)
    return digit_count,combo_name,magnitudes





def check_newfile_alreadyExist(combo_NameList : List[ComboM], new_file_Name:str):


    # check same magnitudes and digit count already exist
    
    new_digit_count,new_combo_name,new_magnitudes = get_magnituesFromFileName(new_file_Name)
    max_id = 0
    for combo_obj in combo_NameList:
        if new_digit_count == combo_obj.digits_num and new_magnitudes == combo_obj.magnitude:
            max_id =  combo_obj.file_id
 
    return max_id


