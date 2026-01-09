from utils.excel_work import excelWork
from schemas import searchResponse
import pandas as pd
from utils.decorators import log_time
from utils.logger import get_logger
import os
import copy


class n3_resultWork:
    def __init__(self):
        self.init_year = 1969
        
        self.n3_df = None
        self.original_n3_df = None
        self.n3_file_ID = "1QL9FWIgkpaBYTzXTNDmLwtvI_qxWVp0AGGphH5LBVSU"
        self.sheet_Name = "n3-normal_search-pipeline"
        self.credential_path = r"credentials/service_account.json"
        self.excelWork_obj = excelWork(credential_path=self.credential_path)
        
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')

        self.original_n3_df = None


    @log_time
    def _load_n3_result(self):
        if self.excelWork_obj.authorize_excelFile(self.n3_file_ID):
            temp_df = self.excelWork_obj.get_dfFromSheet(sheet_name= self.sheet_Name)
            self.original_n3_df = copy.deepcopy(temp_df)
            temp_df = temp_df.iloc[: , 1:] # skip first column "No"
            temp_df  = temp_df.fillna("000")

            #repalce balck values
            self.n3_df = temp_df.replace('xxx', "000")
            self.n3_df = self.n3_df.replace('', "000")



        else:
            print(f"++++++ Unable to load {self.sheet_Name}++++++")




    def _get_RowAndCol_list(self):
        if self.n3_df is None:
            return [],[]
        else:
            row,col = self.n3_df.shape
           
            years_index = self.n3_df.columns.to_list()
            week_index = [x+1 for x in range(row)]

            return years_index, week_index

  




    def get_sub_n3_result(self,start_year,start_week,end_year,end_week) -> pd.DataFrame:
        

        if self.n3_df is None:
            return None

        # including end_year and including week-0
        
        end_year = end_year + 1
        start_week = start_week - 1 # to include start week

        n3_df_arr = self.n3_df.to_numpy()        
        sub_n3_result = n3_df_arr[start_week:end_week,start_year-self.init_year:end_year-self.init_year]
        
        # print("sub_n3_result : ",sub_n3_result)
        return sub_n3_result




    def get_sub_originalN3_result_original_df(self,start_year,start_week,end_year,end_week) -> pd.DataFrame:
            
            if self.original_n3_df is None:
                return None
            
           
            original_N3_df_arr = self.original_n3_df.to_numpy()
            row_indexs = original_N3_df_arr[start_week-1:end_week+1,0].tolist()

            print("row_indexs : ",row_indexs)
            sub_n3_result = self.get_sub_n3_result(start_year,start_week,end_year,end_week)

            return sub_n3_result,row_indexs


    def update_withActual_result(self,searchResponse_obj_list : list,start_year,start_week):
        
       
        # fount one
        for cur_found_obj in searchResponse_obj_list:
            # print("cur_found_list : ",cur_found_obj)
            
            # update each location
            for i in range(len(cur_found_obj.search_points)):
                cur_found_obj.search_points[i].year_index = cur_found_obj.search_points[i].year_index + start_year
                cur_found_obj.search_points[i].row = cur_found_obj.search_points[i].row + start_week
                cur_found_obj.search_points[i].week_index = self.get_element_by_index(cur_found_obj.search_points[i].row)


        return searchResponse_obj_list



    def get_element_by_index(self,index):
        elements = [
            "Prev-13", "Prev-14", "Prev-15", "Prev-16", "Prev-17", "Prev-18", "Prev-19", "Prev-20", "Prev-21", "Prev-22", "Prev-23", "Prev-24",
            "Curr-1", "Curr-2", "Curr-3", "Curr-4", "Curr-5", "Curr-6", "Curr-7", "Curr-8", "Curr-9", "Curr-10", "Curr-11", "Curr-12",
            "Curr-13", "Curr-14", "Curr-15", "Curr-16", "Curr-17", "Curr-18", "Curr-19", "Curr-20", "Curr-21", "Curr-22", "Curr-23", "Curr-24",
            "Next-1", "Next-2", "Next-3", "Next-4", "Next-5", "Next-6", "Next-7", "Next-8", "Next-9", "Next-10", "Next-11", "Next-12"
        ]
        return elements[index - 1] # since array index start from 0