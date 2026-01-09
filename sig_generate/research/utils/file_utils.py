import json
import os

def get_excel_keys(file_name):

    root_path = os.getcwd()
    excel_path = root_path+"/credentials/excel_keys.json"
    # Open and read the JSON file
    with open(excel_path, 'r') as file:
        data = json.load(file)

    return data[file_name]['excel_key']


def get_allExcel_keys():
    root_path = os.getcwd()
    excel_path = root_path+"/credentials/excel_keys.json"
    # Open and read the JSON file
    with open(excel_path, 'r') as file:
        data = json.load(file)
    return dict(data)