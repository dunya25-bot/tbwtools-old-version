from schemas import combo_data



def get_unique_id(combo_data_list : list[combo_data], new_digit_count :int):
    # get next combo_{id} from combo_data_list
    max_id = 1
    for combo_obj in combo_data_list:
        old_digit_count,_,_ = get_magnituesFromFileName(combo_obj.combo_name)
        if new_digit_count == int(old_digit_count):
            max_id += 1
    
    return max_id
    





def generate_key_pairs(n):
    # Use lowercase letters from the alphabet
    num_length = 3
    letters = [chr(ord('a') + i) for i in range(n*num_length)]
    return {letter: index for index, letter in enumerate(letters)}


def get_combo_file_name(combo_data_list : list[combo_data],selected_pattern : list[dict]):

    
    sorted_selections = sorted(
        selected_pattern,
        key=lambda s: (s['location'][1], s['location'][0]),  # sort by col, then by row
        reverse=True  # sort in descending order for magnitude
    )

    #print("sorted_selections : ",sorted_selections)

    real_num_list = [ x['location'] for x in sorted_selections ]
    combo_idx = get_unique_id(combo_data_list, len(real_num_list))
    num_combo = len(real_num_list)
    temp = ""
    for i in range(num_combo -1):
        cur_y,cur_x = real_num_list[i][1],real_num_list[i][0]
        y2,x2 = real_num_list[i+1][1],real_num_list[i+1][0]
        temp = temp + f"#{cur_y-y2}_{cur_x-x2}" # row index first, then column index
        


    combo_file_name = f"{num_combo}#combo_{combo_idx}{temp}"


    return combo_file_name


def generate_letter_index(n):
    # Use lowercase letters from the alphabet
    num_length = 3
    letters = [chr(ord('a') + i) for i in range(n*num_length)]
    letter_index_list = []
    temp_str=""
    for idx,cur_letter in enumerate(letters):
       
        
        temp_str = temp_str+""+str(cur_letter)
        
        if len(temp_str) == num_length:
            letter_index_list.append(temp_str)
            temp_str=""

    return letter_index_list



def contain_atleast_1digit(check_list,combo_list):
    temp = set()
    for _cur_combo in combo_list:
        for key,item in check_list.items():
            if _cur_combo in item:
                temp.add(key)

    for cur_key in check_list.keys():
        if cur_key not in temp:
            return False
        
    return True




def letters_to_binary_str(letter_key_pairs, input_arr):
    max_index = max(letter_key_pairs.values()) + 1
    binary_arr = ['0'] * max_index

    for letter in input_arr:
        if letter in letter_key_pairs:
            binary_arr[letter_key_pairs[letter]] = '1'

    # Split the binary array into groups of 3 for formatting
    chunks = [''.join(binary_arr[i:i+3]) for i in range(0, len(binary_arr), 3)]
    return '_'.join(chunks)


def get_magnituesFromFileName(file_name:str):
    temps = file_name.split("#")
    digit_count = temps[0]
    combo_name =  temps[1]
    magnitudes  = []
    for cur_m in temps[2:]:
        temp = [int(x) for x in cur_m.split("_") ]
        magnitudes.append(temp)
    return digit_count,combo_name,magnitudes