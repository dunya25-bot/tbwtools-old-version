from itertools import combinations
from utils.combo_utils import contain_atleast_1digit,letters_to_binary_str



def generate_combo_key_pairs(input_arr: list):

    combo_result = {}
    check_list = {}
    all_digits = []
    for cur_digit in input_arr:
        temp = []
        for x in cur_digit:
            temp.append(x)
            all_digits.append(x)
        check_list[cur_digit]= temp

    #print("all_digits : ",all_digits)
    #print("check_list : ",check_list)
    
    count = 0
    for r in range(2, len(all_digits) + 1):
        #print(f"\nCombinations with r = {r}:")
        r_key = f"r_{r}"
        r_combo_list = []

        for combo in combinations(all_digits, r):
            combo_list = list(combo)
            
            check_result = contain_atleast_1digit(check_list,combo_list)
            #print("combo_list : ",combo_list)
            #print("check_result : ",check_result)
            if check_result:
                #print("combo_list : ",combo_list)
                count = count +1
                r_combo_list.append(combo_list)

        combo_result[r_key] = r_combo_list

    return combo_result,count




def get_combo_sum(letter_index,real_number_index,real_num_all_digits,combo_key_pairs, letter_key_pairs):
    
    k_combo_num_result = []
    counter = 1


    #print("letter_index : ",letter_index)
    #print("real_number_index : ",real_number_index)


    for r_key, combo_arr in combo_key_pairs.items():
        #print("r_key : ",r_key)
        for cur_combo in combo_arr:
            #print(cur_combo)
           

            sig_name = letters_to_binary_str(letter_key_pairs, cur_combo)
            _combo_sum = 0

            for x in cur_combo:
                _combo_sum = _combo_sum+int(real_num_all_digits[letter_key_pairs[x]])
          
            sig_explain = f"{real_number_index}\n{sig_name} = {_combo_sum}"

            combo_explain =  f"{letter_index}\n{sig_name}"
            _combo_sum = _combo_sum%10

            #print(sig_explain)
            temp_dict =   {
                "no" : counter,
                "sig_name" : f"sig#{sig_name}",
                "combo" : cur_combo,
                "combo_explain" : combo_explain ,
                "sig_explain" : sig_explain,
                "combo_reslut": _combo_sum,
                "r_value" : r_key
            
            }
            k_combo_num_result.append(temp_dict)
            counter = counter+1

    return k_combo_num_result


