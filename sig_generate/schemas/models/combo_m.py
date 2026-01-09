from pydantic import BaseModel,Field
from typing import List
import pandas as pd


class SigM():
    def __init__(self,sig_name,sig_df):
        self.sig_name = sig_name
        self.sig_df  = sig_df


class ComboM(BaseModel):
    digits_num: int = 0
    name: str = ""
    full_name: str = ""
    file_id: str = ""
    magnitude: List[List[int]] = []  # List of list of integers
    sig_list : List = []
