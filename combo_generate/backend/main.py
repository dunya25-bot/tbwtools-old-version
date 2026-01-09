from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import uvicorn
import time
import os
import numpy as np
from utils import combo_utils
from utils import utils
from utils.combo import generate_combo_key_pairs, get_combo_sum
from fastapi import Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import JWTError, jwt
import requests
import json
from dotenv import load_dotenv
from schemas import SearchRequest
from contextlib import asynccontextmanager
from dataServices.n3Result_work import n3_resultWork
from dataServices.search_work import searchWork
from dataServices.comboResult_work import comboResultWork
from dataServices.allcombo_generate import allComboGenerate
from utils.logger import get_logger
from schemas import pattern_search_data
from dataServices.pattern_search import PatternSearch
from dataServices.search_options import searchOptions



load_dotenv()
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.getcwd() + '/credentials/service_account.json'

frontend_url = os.getenv("FRONTEND_URL")
logger = get_logger(production=os.getenv('ENV') == 'prod')


if not frontend_url:
    raise ValueError("FRONTEND_URL not set")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Load any required data
    n3_result_obj = n3_resultWork()
    n3_result_obj._load_n3_result()
    app.state.n3_result_obj = n3_result_obj

    comboResultWork_obj = comboResultWork()
    comboResultWork_obj.load_Allcombo_data()
    app.state.comboResultWork_obj = comboResultWork_obj

    yield
    # Cleanup: The app.state is automatically cleared.

def updateStartUp_Data(request: Request):
    n3_result_obj = n3_resultWork()
    n3_result_obj._load_n3_result()
    request.app.state.n3_result_obj = n3_result_obj

    comboResultWork_obj = comboResultWork()
    comboResultWork_obj.load_Allcombo_data()
    request.app.state.comboResultWork_obj = comboResultWork_obj

def update_GeneratedComboData(combo_file_name: str, request: Request):
    comboResultWork_obj = request.app.state.comboResultWork_obj
    comboResultWork_obj.update_GeneratedComboData(combo_file_name)




app = FastAPI(lifespan=lifespan)

# Enable CORS so frontend can talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Selection(BaseModel):
    number: str
    location: List[int]  # [row, column]

# Global state for selected numbers
selections = []
combo_data_dict = []
combo_file_name = ""

### JWT token access

# Secret key and algorithm
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# Load Fake user data
with open('config.json', 'r') as config_file:
    config = json.load(config_file)
USER_DB = config['user_db']

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def authenticate_user(username: str, password: str):
    for user in USER_DB:
        if username == user["username"]:
            if verify_password(password, user["hashed_password"]):
                return {"username": username}
    return False

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)




@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user["username"]})
    print("user : ",user)
    print("access_token : ",access_token)

    return {"access_token": access_token, "token_type": "bearer"}

## check JWT token access
@app.get("/protected")
def protected_route(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username not in [user["username"] for user in USER_DB]:
            raise HTTPException(status_code=401, detail="Invalid user")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    for user in USER_DB:
        if username == user["username"]:
            return {"username": username, "hashed_password": user["hashed_password"]}
    
    raise HTTPException(status_code=401, detail="Invalid user")

### Application code

@app.get("/")
def home(current_user_data: dict = Depends(protected_route)):
    logger.debug(f"User data: {current_user_data}")
    str_out = f"FRONTEND_URL: {os.getenv('FRONTEND_URL')} | SIG_GENERATE_URL: {os.getenv('SIG_GENERATE_URL')} | SECRET_KEY: {os.getenv('SECRET_KEY')}"
    return {"message": str_out}


@app.get("/get_n3_result")
def get_n3_result(request: Request, current_user_data: dict = Depends(protected_route)):
    n3_result_obj = request.app.state.n3_result_obj

    start_week = int(request.query_params.get("start_week"))
    start_year = int(request.query_params.get("start_year"))
    end_week = int(request.query_params.get("end_week"))
    end_year = int(request.query_params.get("end_year"))

    n3_result,row_indexs =n3_result_obj.get_sub_originalN3_result_original_df(start_year,start_week,end_year,end_week)
    return {"n3_result" :  np.array(n3_result).tolist(),"row_indexs":row_indexs}


@app.post("/combo")
def generate_combos(data: List[dict], current_user_data: dict = Depends(protected_route)):
    
    print("####")
    print(data)
    print("####"*20)



    real_num_list = [x['number'] for x in data]
    digits_length = 3  # for N3 result it will be always 3
    temp = np.array([list(x) for x in real_num_list])

    letter_index_list = combo_utils.generate_letter_index(len(real_num_list))
    letter_key_pairs = combo_utils.generate_key_pairs(len(real_num_list))
    combo_key_pairs, num_combos = generate_combo_key_pairs(letter_index_list)

    real_num_all_digits = np.reshape(temp, (1, len(real_num_list) * digits_length))[0]

    letter_index = ""
    real_number_index = ""
    for x, y in zip(letter_index_list, real_num_list):
        letter_index = letter_index + "_" + x
        real_number_index = real_number_index + "_" + y

    letter_index = letter_index[1:]
    real_number_index = real_number_index[1:]


    #check is_1_number_combo, 1num_combo must be only 4 length
    # if true then, add split number as signature
    if num_combos == 4:
        combo_key_pairs["1"] = [['a'], ['b'],['c']]



    global combo_data_dict
    combo_data_dict = get_combo_sum(letter_index, real_number_index,
                                    real_num_all_digits, combo_key_pairs, letter_key_pairs)
    
    #print("combo_data_dict : ", combo_data_dict)

    return combo_data_dict

@app.post("/start-combo-generation")
async def start_combo_generation(data: List[dict], request: Request, current_user_data: dict = Depends(protected_route)):
    combo_data_list = request.app.state.comboResultWork_obj.all_combo_data
    combo_file_name = combo_utils.get_combo_file_name(combo_data_list=combo_data_list, selected_pattern=data)

    global combo_data_dict
    if not combo_data_dict:
        return {"status": "error", "message": "No combo data generated. Please click 'Generate Combo' button first."}
    
    sig_list = list({item['sig_name'] for item in combo_data_dict})
    sig_generate_url = f"{os.getenv('SIG_GENERATE_URL')}/process-sig-generate"
    
    payload = {
        "username": current_user_data["username"],
        "user_hased_password": current_user_data["hashed_password"],
        "combo_file_name": combo_file_name,
        "sig_list": sig_list
    }

    try:
        response = requests.post(sig_generate_url, json=payload)
        result = response.json()
        response_status = result['status']
        reponse_message = f"{combo_file_name}: {result['message']}"
        
        if response_status == "success":
            # add combo data to all_combo_data
            update_GeneratedComboData(combo_file_name, request)

        return {"status": response_status, "message": reponse_message, "data": result}

    except Exception as e:
        return {"status": "error", "message": str(e)}

### Search API
@app.post("/search")
async def search(search_request: SearchRequest, request: Request, current_user_data: dict = Depends(protected_route)):
    logger.debug(f"Received search request with data: {search_request}")
    

    


    searchWork_obj = searchWork()
    if search_request.options.isComboSearch:
        combo_result_obj = request.app.state.comboResultWork_obj

        if search_request.options.start_year < combo_result_obj.init_year:
            return {"status": "error", "message": "Start year is less than init year"}

        searchOptions_obj = searchOptions(search_request.searchData,search_request.options)

        if not searchOptions_obj.get_comboSearchable():
            return {"status": "error", "message": "Invalid Combo Input"}
        
        if not utils.validate_combo_signature(combName_list = search_request.options.comboNumberList, signature = search_request.options.signature):
            return {"status": "error", "message": "Invalid signature for selected combo " }

        
        results_list = searchWork_obj.search_inCombo_result(combo_result_obj, search_request)


        
    else:
        n3_result_obj = request.app.state.n3_result_obj
        results_list = searchWork_obj.search_inN3_result(n3_result_obj, search_request)
    
    return results_list



@app.get("/get-combo-list")
def get_combo_list(request: Request, current_user_data: dict = Depends(protected_route)):
    combo_result_obj = request.app.state.comboResultWork_obj
    combo_list = combo_result_obj.get_combo_nameList()
    return combo_list



@app.get("/get-comboNumber-list")
def get_comboNumber_list(request: Request, current_user_data: dict = Depends(protected_route)):
    combo_result_obj = request.app.state.comboResultWork_obj

    
    combo_list = combo_result_obj.get_combo_nameList()
    temp_dict  = {}
    
    for combo_name in combo_list:
        digit_count,combo_name,magnitudes = utils.get_magnituesFromFileName(combo_name)
        combo_name_index = int(combo_name.split("_")[1])

        if digit_count not in temp_dict.keys():
            temp_dict[digit_count] = combo_name_index
        else:
            if combo_name_index > temp_dict[digit_count]:
                temp_dict[digit_count] = combo_name_index
        
        
    comboNumber_list = []
    for key,value in temp_dict.items():
        comboNumber_list.append(f"{key}#comboTotal_{value}")
    return comboNumber_list




@app.post("/generate-all-combo")
async def generate_all_combo(user_selection: dict, request: Request, current_user_data: dict = Depends(protected_route)):
    combo_result_obj = request.app.state.comboResultWork_obj
    allComboGenerate_obj = allComboGenerate(combo_result_obj=combo_result_obj)

    selected_combo_list = user_selection.get("combo_list")
    combo_data = allComboGenerate_obj._prepareToGenerate_all_combo(selected_combo_list)
    
    payload = {
        "username": current_user_data["username"],
        "user_hased_password": current_user_data["hashed_password"],
        "combo_list": combo_data,
    }

    combo_generate_url = f"{os.getenv('SIG_GENERATE_URL')}/process-regenerate-all-combo"
    
    try:
        response = requests.post(combo_generate_url, json=payload)
        result = response.json()
        response_status = result['status']
        reponse_message = f"{combo_file_name}: {result['message']}"
        
        if response_status == "success":
            updateStartUp_Data(request)
            
            logger.info("Combo data updated successfully")
  
        return {"status": response_status, "message": reponse_message, "data": result}

    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.post("/combo-pattern-search")
async def combo_pattern_search(data: pattern_search_data, request: Request, current_user_data: dict = Depends(protected_route)):
    
    logger.debug(f"Received combo-pattern-search request with data: {data}")

    # mock data
    # Covert to previous format selected_combo_list
    temp_list = [{'number': str(x.value) , 'location': [x.row,x.col]} for x in data.selected_combo_list]
    combo_data_dict = generate_combos(data=temp_list)
    combo_sig_list = list({item['sig_name'] for item in combo_data_dict})

    combo_data_list = request.app.state.comboResultWork_obj.all_combo_data
    combo_file_name = combo_utils.get_combo_file_name(combo_data_list=combo_data_list, selected_pattern=temp_list)

    
    n3_result_obj = request.app.state.n3_result_obj
    sub_n3_result,_ = n3_result_obj.get_sub_originalN3_result_original_df(data.data_range.start_year,data.data_range.start_week,
                                                                     data.data_range.end_year,data.data_range.end_week)



    
   


    pattern_search_obj = PatternSearch()
    pattern_search_obj.load_sig_patterns(combo_sig_list,sub_n3_result)
    result_dict = pattern_search_obj.get_pattern_search_data(pattern_search_data = data,combo_file_name=combo_file_name)




    return {"status": "success", "result_dict": result_dict}




if __name__ == "__main__":
    uvicorn.run("main:app", host='0.0.0.0', port=8000, reload=True)
