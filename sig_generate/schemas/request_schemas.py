from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional

class Sig_GenerateModel(BaseModel):
    username : str
    user_hased_password   : str
    combo_file_name: str
    sig_list: List[str]

    class Config:
        schema_extra = {
            "example": {
                "username": "user1",
                "user_hased_password": "user1",
                "combo_file_name": "3#combo_3#2_1#2_2",
                "sig_list": [
                    "sig#000_0001_001",
                    "sig#000_1001_001"
                ]
            }
        }

class comboModel(BaseModel):
    combo_file_name: str
    sig_list: List[str]


class RegenerateAllComboModel(BaseModel):
    username : str
    user_hased_password   : str
    combo_list : List[comboModel]

    class Config:
        schema_extra = {
            "example": {
                "username": "user1",
                "user_hased_password": "user1",
                "combo_list": [
                    {
                        "combo_file_name": "3#combo_3#2_1#2_2",
                        "sig_list": [
                            "sig#000_0001_001",
                            "sig#000_1001_001"
                        ]
                    }
                ]
            }
        }

