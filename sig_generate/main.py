from fastapi import FastAPI, Request, HTTPException
import os
import uvicorn
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from schemas.request_schemas import Sig_GenerateModel, RegenerateAllComboModel
from dataServices.n3Result_work import n3_resultWork
from dataServices.combo_work import comboWork
from fastapi.middleware.cors import CORSMiddleware
from dataServices.allcombo_generate import allComboGenerate
import json

load_dotenv()
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.getcwd() + '/credentials/service_account.json'

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load any required data
    n3_result_obj = n3_resultWork()
    n3_result_obj._load_n3_result()
    app.state.n3_result_obj = n3_result_obj

    combo_work_obj = comboWork()
    combo_work_obj._load_combo_fileName_list()
    app.state.combo_work_obj = combo_work_obj

    yield
    # Cleanup is automatic

def updateStartUp_Data(request: Request):
    n3_result_obj = n3_resultWork()
    n3_result_obj._load_n3_result()
    request.app.state.n3_result_obj = n3_result_obj

    combo_work_obj = comboWork()
    combo_work_obj._load_combo_fileName_list()
    request.app.state.combo_work_obj = combo_work_obj

react_app_url = os.getenv("REACT_APP_BACKEND_URL")
if not react_app_url:
    raise ValueError("REACT_APP_BACKEND_URL not set")

app = FastAPI(lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[react_app_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load Fake user data
with open('config.json', 'r') as config_file:
    config = json.load(config_file)
USER_DB = config['user_db']

def authenticate_user(username: str, user_hased_password: str):
    for user in USER_DB:
        if username == user["username"] and user_hased_password == user["hashed_password"]:
            return True
    return False

@app.get("/")
def home(username: str, user_hased_password: str):
    if not authenticate_user(username, user_hased_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    str_out = f"REACT_APP_BACKEND_URL: {os.getenv('REACT_APP_BACKEND_URL')}"
    return {"message": str_out}

@app.post("/process-sig-generate")
def process_combos(sig_requestModel: Sig_GenerateModel, request: Request):
    if not authenticate_user(sig_requestModel.username, sig_requestModel.user_hased_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    n3_result_obj = request.app.state.n3_result_obj
    combo_work_obj = request.app.state.combo_work_obj

    succes_folder = combo_work_obj._create_comboFolder(file_Name=sig_requestModel.combo_file_name)

    if succes_folder:
        sig_generate_result = combo_work_obj._create_sigFiles(
            file_Name=sig_requestModel.combo_file_name,
            n3_df_obj=n3_result_obj,
            sig_list=sig_requestModel.sig_list
        )

        if sig_generate_result:
            updateStartUp_Data(request)

        return {
            "combo_file_name": sig_requestModel.combo_file_name,
            "sig_list": sig_requestModel.sig_list,
            "status": "success" if sig_generate_result else "failed",
            "message": "Created successfully" if sig_generate_result else "Failed in Sig Generation"
        }
    else:
        return {
            "message": "Pattern already exist",
            "status": "failed"
        }

@app.post("/process-regenerate-all-combo")
def process_regenerate_all_combo(regenerate_all_combo_model: RegenerateAllComboModel, request: Request):
    if not authenticate_user(regenerate_all_combo_model.username, regenerate_all_combo_model.user_hased_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    updateStartUp_Data(request)

    allComboGenerate_obj = allComboGenerate(
        n3_result_obj=request.app.state.n3_result_obj,
        combo_work_obj=request.app.state.combo_work_obj
    )

    regenerate_result = allComboGenerate_obj._start_regenrate_all_combo(request_combo_list=regenerate_all_combo_model.combo_list)

    if regenerate_result:
        return {"message": "Updated Successfully", "status": "success"}
    else:
        return {"message": "Failed in Regenerate All Combo", "status": "failed"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8888, reload=True)