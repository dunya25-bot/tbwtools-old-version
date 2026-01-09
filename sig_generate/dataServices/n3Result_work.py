from utils.excel_work import excelWork

class n3_resultWork:
    def __init__(self):
        self.n3_df = None
        self.n3_file_ID = "1QL9FWIgkpaBYTzXTNDmLwtvI_qxWVp0AGGphH5LBVSU"
        self.sheet_Name = "n3_combos_search-pipeline"
        self.credential_path = r"credentials/service_account.json"
        self.excelWork_obj = excelWork(credential_path=self.credential_path)
        self.week_index = []
        self.years_index = []
        




    def _load_n3_result(self):
        if self.excelWork_obj.authorize_excelFile(self.n3_file_ID):
            temp_df = self.excelWork_obj.get_dfFromSheet(sheet_name= self.sheet_Name)

            self.week_index = temp_df["No"].to_list() # get week index
            self.years_index = temp_df.columns.to_list()[1:] # skip first column "No"


            temp_df = temp_df.iloc[: , 1:]
            temp_df  = temp_df.fillna("---")

            #repalce balck values
            self.n3_df = temp_df.replace('xxx', "000")
            self.n3_df = self.n3_df.replace('', "---")


        else:
            print(f"++++++ Unable to load {self.sheet_Name}++++++")

