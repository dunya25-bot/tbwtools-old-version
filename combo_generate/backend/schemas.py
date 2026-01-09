from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from google.cloud.storage.blob import Blob
import pandas as pd




class SearchItem(BaseModel):
    searchNum: str
    y : int
    x : int



class Options(BaseModel):
    normal: bool
    powerDigits: bool
    horoscopeDigits: bool
    isComboSearch: bool
    roundNumber: bool
    start_year: int
    start_week: int
    end_year: int
    end_week: int
    comboNumberList: List[str]
    signature : str

class SearchRequest(BaseModel):
    searchData: List[SearchItem]
    options: Options


class searchMagnitue(BaseModel):
    search_points : List[SearchItem]
    x_length : int
    y_length : int


class foundItem(BaseModel):
    foundAs : str
    year_index : int
    row : int
    week_index : str


class searchResponse(BaseModel):
    search_points : List[foundItem]
    results_str: str
    foundAs_str: str
    formula_str: str

    def __str__(self) -> str:
        return f"\n results_str : {self.results_str}\n foundAs_str : {self.foundAs_str}\n formula_str : {self.formula_str}"


class sig_data(BaseModel):
    sig_name : str
    sig_df : pd.DataFrame
    class Config:
        arbitrary_types_allowed = True  # This allows any type, including Blob

class combo_data(BaseModel):
    combo_name : str
    sig_list : List[sig_data]
    

class selected_pattern_data(BaseModel):
    key : str
    row : int
    col : int
    value : str
    year : int

class data_range(BaseModel):
    start_year : int
    end_year : int
    start_week : int
    end_week : int


class pattern_search_data(BaseModel):
    selected_combo_list : List[selected_pattern_data]
    selected_pattern_list : List[selected_pattern_data]
    data_range : data_range

    