from schemas import SearchItem, Options
from typing import List
from copy import deepcopy
from utils.logger import get_logger
import os

class searchOptions:
    def __init__(self,search_data : List[SearchItem] ,search_options : Options):
        self.__search_data = search_data
        self.__search_options = search_options

    
        self.__comboSearchable = True
        self.__roundNumberSearchable = True
        self.logger = get_logger(production=os.getenv('ENV') == 'prod')

        self.check_forComboSearch()



    def power_digits(self,input_str : str):
        translation_table = str.maketrans("0123456789", "5678901234")
        return input_str.translate(translation_table)


    def horoscope_digits(self,input_str : str):
        translation_table = str.maketrans("0123456789", "7845239016")
        return input_str.translate(translation_table)

    def normal_digits(self,input_str):
        return input_str



    def get_roundNumbers(self, input_str):
        from itertools import permutations
        # Generate all unique permutations of the input string
        unique_perms = set(permutations(input_str))
        # Convert each permutation tuple back to string
        return [''.join(p) for p in unique_perms]


    
    def get_comboNumber(self):
        new_searchData = deepcopy(self.__search_data)

        for i in range(len(new_searchData)):
            new_searchData[i].searchNum = new_searchData[i].searchNum.replace("_","").replace("*","")

        return new_searchData



    def get_allRoundNumbers(self):

        input_str = ""
        for cur_searchItem in self.__search_data:
            input_str += cur_searchItem.searchNum.replace("_","").replace("*","")
        
        roundNumberList = self.get_roundNumbers(input_str)


        combo_roundNumberList = []
        new_searchData = self.__search_data.copy()
        for cur_roundNumber in roundNumberList:

           
            
            for i in range(len(cur_roundNumber)):
                self.logger.debug("cur_roundNumber[i] : ",cur_roundNumber[i])
                new_searchData[i].searchNum = cur_roundNumber[i]


            
            combo_roundNumberList.append(deepcopy(new_searchData))
            self.logger.debug("new_searchData : ",new_searchData)
            self.logger.debug("####################")

        self.logger.debug({"combo_roundNumberList" : combo_roundNumberList})

        return combo_roundNumberList

    



    def check_forComboSearch(self):

        for cur_searchItem in self.__search_data:
            # remove "_" and  "*" from searchNum
            searchNum = cur_searchItem.searchNum.replace("_","").replace("*","")
            
            # check if the length of searchNum is greater than 1
            if len(searchNum) != 1:
                self.__comboSearchable = False
                self.__roundNumberSearchable = False
                return


        self.__comboSearchable = True
        self.__roundNumberSearchable = True
    
        
    


    def get_comboSearchable(self):
        return self.__comboSearchable
        
    def get_roundNumberSearchable(self):
        return self.__roundNumberSearchable

    

    
        

        
        





