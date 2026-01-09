from dataServices.comboResult_work import comboResultWork
import time


def test_comboResultWork():
    comboResultWork_obj = comboResultWork()
    comboResultWork_obj.authorize_bucket()
    start_time = time.time()
    success = comboResultWork_obj.read_allCombo_data_concurrent()
    print("success : ",success)
    if success:
        print(f"\nSuccessfully read {len(comboResultWork_obj.combos_data)} combo objects.")
        
        # Iterate through all combo_obj data
        for combo_obj in comboResultWork_obj.combos_data:
            print(f"\nCombo Name: {combo_obj.combo_name}")
            print(f"  Number of Sig Data files: {len(combo_obj.sig_list)}")
            for sig_obj in combo_obj.sig_list:  
                print(f"    Sig Name: {sig_obj.sig_name}")
                print(f"    Sig Data: {sig_obj.sig_df.shape}")
                
        
    print("Time taken: ", time.time() - start_time)

    
test_comboResultWork()