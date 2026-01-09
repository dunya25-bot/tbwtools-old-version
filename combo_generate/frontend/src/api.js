import axios from 'axios';

const API_URL = process.env.REACT_APP_API_KEY;


export const login = async (username, password) => {

    // console.log(username, password);
    // console.log(API_URL)
    const params = new URLSearchParams();
    params.append('username', username);
    params.append('password', password);

  
    const res = await axios.post(`${API_URL}/token`, params, {
      headers: {
        'Content-Type': 'application/x-www-form-urlencoded'
      }
    });

    console.log(res.data);
    // Store token
    return res.data.access_token;
  };


