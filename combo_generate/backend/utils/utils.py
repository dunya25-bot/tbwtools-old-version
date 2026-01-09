
def get_magnituesFromFileName(file_name:str):
    temps = file_name.split("#")
    digit_count = temps[0]
    combo_name =  temps[1]
    magnitudes  = []
    for cur_m in temps[2:]:
        temp = [int(x) for x in cur_m.split("_") ]
        magnitudes.append(temp)
    return digit_count,combo_name,magnitudes





def validate_combo_signature(combName_list, signature):

    """
    combos = ['6#comboTotal_1', '3#comboTotal_4']
    signature = '101_001_111_010'  # True
    signature = '101_001_110_000'  # False
    """

    if len(signature) == 0:
        return True


    # Step 1: Extract the max value from combo names
    try:
        max_combo = max(int(combo.split('#')[0]) for combo in combName_list)
    except ValueError:
        return False  # in case of invalid format

    # Step 2: Split and validate the signature
    sig_parts = signature.split('_')

    # Rule 1: Number of parts must not exceed max_combo
    if len(sig_parts) > max_combo:
        return False

    # Rule 2: Each part must be exactly 3 characters and only contain 0 or 1
    for part in sig_parts:
        if len(part) != 3 or any(c not in '01' for c in part):
            return False

    return True


def is_columnwise_match(sigfile_name, signature):
    is_match = True

    for i in range(len(signature)):
        if sigfile_name[i] != signature[i]:
            is_match = False
            break
    return is_match