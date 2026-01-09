from dataServices.n3Result_work import n3_resultWork
from schemas import SearchRequest,searchMagnitue,SearchItem,Options
from schemas import searchResponse,foundItem
import numpy as np
from dataServices.search_options import searchOptions
from dataServices.comboResult_work import comboResultWork
from utils.logger import get_logger
import os
import copy

class searchWork:
    def __init__(self):
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')
        self.skip_str = ["_","*"]
        pass


    def prepare_location(self,searchData) -> searchMagnitue:

        """
        1. prepare location for search by defining the origin point
        and calculate the relative location of each number
        2. calcaute rectangle size for search
        """
        prepared_data = []

        # initialize cur_y, cur_x
        cur_x, cur_y = 0,0
        
        p_x, p_y = searchData[0].x, searchData[0].y
        y_values = []
        x_values = []
        
        for search_item  in searchData:
            cur_x,cur_y = search_item.x, search_item.y
            new_x, new_y = search_item.x - p_x, search_item.y - p_y    
            

            search_item = SearchItem(searchNum=search_item.searchNum,x = new_x, y=new_y)
            prepared_data.append(search_item)

            x_values.append(cur_x)
            y_values.append(cur_y)
        
        
        y_length = max(y_values) - min(y_values) 
        x_length = max(x_values) - min(x_values) 

        searchMagnitue_obj = searchMagnitue(search_points=prepared_data,
                                            x_length=x_length,
                                            y_length=y_length)
       
        return searchMagnitue_obj


    def is_same_Numbers(self,cur_num : str, searchNum : str):
        """
        cur_num : number from n3 result or combo result
        searchNum : number from search data
        """
        
        if len(cur_num) == 1 and len(searchNum) == 1:
            return cur_num == searchNum
        
        for x,y in zip(cur_num,searchNum):
            if y in self.skip_str:
                continue
            else:
                if x != y:
                    return False
        return True




    def search_in_df(self,searchMagnitue_obj : searchMagnitue,sub_n3_result_arr : np.array, num_provider:callable ):
        row,col = sub_n3_result_arr.shape
        results_list = []

        # Loop over columns with j
        for j in range(col):
            
            # filter not to exceed the calculated rectangle size
            if (j+ searchMagnitue_obj.y_length >= col)  :   
                break
            isFound = True

            # Loop over rows with i
            for i in range(row):
                
                # filter not to exceed the calculated rectangle size
                if (i + searchMagnitue_obj.x_length >= row):   
                    break

                isFound = True
                searchResponse_obj = searchResponse(search_points=[],
                                                    results_str="",
                                                    foundAs_str="",
                                                    formula_str="")

  
                for cur_searchItem in searchMagnitue_obj.search_points:
                    searchNum = str(cur_searchItem.searchNum)
                    row_w,col_w = cur_searchItem.x , cur_searchItem.y

                    # Update location index with calculated magnitue
                    new_i, new_j = i + row_w, j + col_w

                    # Get the number from sub n3 result
                    original_n3_num = str(sub_n3_result_arr[new_i, new_j])
                    sub_n3_num = num_provider(original_n3_num)
                   
                    # Check if the number is same
                    if not self.is_same_Numbers(cur_num=sub_n3_num, searchNum=searchNum):
                        isFound = False
                        break


                    SearchItem_obj = foundItem(foundAs=original_n3_num,
                                                year_index=new_j,
                                                row = new_i,
                                                week_index = str(new_i))

                                                        
                    
                    searchResponse_obj.results_str = f"{searchResponse_obj.results_str.strip()} {original_n3_num}"
                    searchResponse_obj.foundAs_str = f"{searchResponse_obj.foundAs_str.strip()} {sub_n3_num}"
                    searchResponse_obj.formula_str = f"{searchResponse_obj.formula_str.strip()} {searchNum}"
                    
                    searchResponse_obj.search_points.append(SearchItem_obj)
                    

                if isFound:
                    self.logger.debug(searchResponse_obj)
                    results_list.append(searchResponse_obj)
            

        return results_list



    def search_inN3_result(self,n3_result_obj : n3_resultWork,search_request : SearchRequest):

        search_data = search_request.searchData
        search_option  =search_request.options
        searchOptions_obj = searchOptions(search_data,search_option)
        
        sub_n3_result = n3_result_obj.get_sub_n3_result(start_year=search_option.start_year,
                                                        start_week=search_option.start_week,
                                                        end_year=search_option.end_year,
                                                        end_week=search_option.end_week)
                                                        
        if sub_n3_result is None:
            print("sub_n3_result is None")
            return []

        sub_n3_result_arr = np.array(sub_n3_result)
       

        results_list = []

        # prepare digit functions
        normalDigit_func = searchOptions_obj.normal_digits
        powerDigit_func = searchOptions_obj.power_digits
        horoscopeDigit_func = searchOptions_obj.horoscope_digits
        
   
        ## Normal Digit Search
        if search_option.normal:
            self.logger.debug("Normal Digit Search")
            searchMagnitue_obj = self.prepare_location(search_data)
            searchReponse_obj_list = self.search_in_df(searchMagnitue_obj,sub_n3_result_arr,
                                                    num_provider=normalDigit_func)

            
            
            searchReponse_obj = n3_result_obj.update_withActual_result(searchReponse_obj_list,
                                                                start_year=search_option.start_year,
                                                                start_week=search_option.start_week)

            results_list.append({"normal":searchReponse_obj})
            self.logger.debug("_" * 50)

        ## Power Digit Search 
        if search_option.powerDigits:
            self.logger.debug("Power Digit Search")
            searchMagnitue_obj = self.prepare_location(search_data)
            powerResponse_obj_list = self.search_in_df(searchMagnitue_obj, sub_n3_result_arr,
                                                    num_provider=powerDigit_func)
            powerResponse_obj = n3_result_obj.update_withActual_result(powerResponse_obj_list,
                                                                start_year=search_option.start_year,
                                                                start_week=search_option.start_week)
            if powerResponse_obj:  # Only add if we found results
                results_list.append({"powerDigits": powerResponse_obj})
            self.logger.debug("_" * 50)

        ## Search for horoscope digits
        if search_option.horoscopeDigits:
            self.logger.debug("Horoscope Digit Search")
            searchMagnitue_obj = self.prepare_location(search_data)
            horoscopeResponse_obj_list = self.search_in_df(searchMagnitue_obj, sub_n3_result_arr,
                                                    num_provider=horoscopeDigit_func)
            horoscopeResponse_obj = n3_result_obj.update_withActual_result(horoscopeResponse_obj_list,
                                                                start_year=search_option.start_year,
                                                                start_week=search_option.start_week)
            if horoscopeResponse_obj:  # Only add if we found results
                results_list.append({"horoscopeDigits": horoscopeResponse_obj})                                                    
            self.logger.debug("_" * 50)

        ## Toggle Button Action : Round Number Search
        if search_option.roundNumber:
            self.logger.debug(f"Round Number Search and get_roundNumberSearchable : {earchOptions_obj.get_roundNumberSearchable()}")
            

            if searchOptions_obj.get_roundNumberSearchable():

                self.logger.debug(f"{searchOptions_obj.get_allRoundNumbers()}")

                
                round_number_list = []
                
                for new_searchData in searchOptions_obj.get_allRoundNumbers():

                    searchMagnitue_obj = self.prepare_location(new_searchData)
                    searchReponse_obj_list = self.search_in_df(searchMagnitue_obj,sub_n3_result_arr,
                                                            num_provider=normalDigit_func)
                    searchReponse_obj = n3_result_obj.update_withActual_result(searchReponse_obj_list,
                                                                        start_year=search_option.start_year,
                                                                        start_week=search_option.start_week)
                    if searchReponse_obj:  # Only add if we found results
                        round_number_list.append(searchReponse_obj)
                       
                results_list.append({"roundNumber":round_number_list})
                self.logger.debug("_" * 50)

            else:
                results_list.append({"roundNumber" : "Current number selection cannot perform Round number Search"})
            
            
            self.logger.debug("_" * 50)




        return results_list





    def search_inCombo_result(self,combo_result_obj : comboResultWork,search_request : SearchRequest):
        search_data = search_request.searchData
        search_option  = search_request.options
        searchOptions_obj = searchOptions(search_data,search_option)



        # prepare digit functions
        normalDigit_func = searchOptions_obj.normal_digits
        powerDigit_func = searchOptions_obj.power_digits
        horoscopeDigit_func = searchOptions_obj.horoscope_digits
    

        # Filter combo base on comboNumberList
        
        filtered_combo_list = combo_result_obj.filter_combo_data(search_option.comboNumberList)
        

        combo_final_result = []

        new_searchData = searchOptions_obj.get_comboNumber()
        searchMagnitue_obj = self.prepare_location(new_searchData)


        for combo_data in filtered_combo_list:
            

            cur_comboData_withFiltered_sig_list = combo_result_obj.filter_sig_data(current_combo_data = copy.deepcopy(combo_data),
                                                                    signature = search_option.signature)  
            # for debugging
            str_out = f"combo_name : {combo_data.combo_name} | no_sig : {len(combo_data.sig_list)} | filtered_sig : {len(cur_comboData_withFiltered_sig_list.sig_list)}"
            self.logger.debug(str_out)




            cur_sig_list = cur_comboData_withFiltered_sig_list.sig_list

            
            result_sig = {}

            if search_option.normal: 
                result_sig["normal"] = []

            if search_option.powerDigits:
                result_sig["powerDigits"] = []

            if search_option.horoscopeDigits:
                result_sig["horoscopeDigits"] = []
        
            if search_option.roundNumber:
                result_sig["roundNumber"] = []


            for cur_sig in cur_sig_list:

                sub_combo_df = combo_result_obj.get_subCombo_data(start_year=search_option.start_year,
                                                            start_week=search_option.start_week,
                                                            end_year=search_option.end_year,
                                                            end_week=search_option.end_week,
                                                            combo_df=cur_sig.sig_df)

                self.logger.debug(f"sub_combo_df : {sub_combo_df.shape}")

                ## Normal Digit Search
                if search_option.normal:
                    self.logger.debug("Combo : Normal Digit Search")


                    searchReponse_obj_list = self.search_in_df(searchMagnitue_obj,sub_combo_df,
                                                num_provider=normalDigit_func)

                    searchReponse_obj = combo_result_obj.update_withActual_result(searchReponse_obj_list,
                                                            start_year=search_option.start_year,
                                                    start_week=search_option.start_week)

                    if searchReponse_obj:  # Only add if we found results
                        result_sig["normal"].append(
                            {"sig_name" : cur_sig.sig_name,
                            "result" : searchReponse_obj} )

                    self.logger.debug("#" * 50)
                        
                ## Power Digit Search
                if search_option.powerDigits:
                    self.logger.debug("Combo : Power Digit Search")
                    powerResponse_obj_list = self.search_in_df(searchMagnitue_obj,sub_combo_df,
                                                num_provider=powerDigit_func)

                    powerResponse_obj = combo_result_obj.update_withActual_result(powerResponse_obj_list,
                                                            start_year=search_option.start_year,
                                                            start_week=search_option.start_week)

                    if powerResponse_obj:  # Only add if we found results
                        result_sig["powerDigits"].append(
                                                    {"sig_name" : cur_sig.sig_name,
                                                    "result" : powerResponse_obj} )

                    self.logger.debug("#" * 50)


                ## Power Digit Search
                if search_option.horoscopeDigits:
                    self.logger.debug("Combo : Horoscope Digit Search")
                    horoscopeResponse_obj_list = self.search_in_df(searchMagnitue_obj,sub_combo_df,
                                                num_provider=horoscopeDigit_func)

                    horoscopeResponse_obj = combo_result_obj.update_withActual_result(horoscopeResponse_obj_list,
                                                            start_year=search_option.start_year,
                                                            start_week=search_option.start_week)

                    if horoscopeResponse_obj:  # Only add if we found results
                        result_sig["horoscopeDigits"].append(
                                                    {"sig_name" : cur_sig.sig_name,
                                                    "result" : horoscopeResponse_obj} )   

                    self.logger.debug("#" * 50)



                ### Toggle Button Action : Round Number Search
                if search_option.roundNumber:

                    if searchOptions_obj.get_roundNumberSearchable():
                        self.logger.debug("Combo : Round Number Search")
                        roundNumberResponse_obj_list = self.search_in_df(searchMagnitue_obj,sub_combo_df,
                                                    num_provider=normalDigit_func)

                        roundNumberResponse_obj = combo_result_obj.update_withActual_result(roundNumberResponse_obj_list,
                                                                start_year=search_option.start_year,
                                                        start_week=search_option.start_week)

                        if roundNumberResponse_obj:  # Only add if we found results
                            result_sig["roundNumber"].append(
                                                    {"sig_name" : cur_sig.sig_name,
                                                    "result" :roundNumberResponse_obj} )
                    else:
                        result_sig["roundNumber"].append({"roundNumber" : "Current number selection cannot perform Round number Search"})

                    self.logger.debug("#" * 50)
            

            # if there is no data in result_sig, skip

            for key in result_sig.keys():
                if len(result_sig[key]) != 0:
                    combo_final_result.append({
                        "combo_name": combo_data.combo_name,
                        "sig_list": result_sig
                    })
                    break

    

                        
        return combo_final_result