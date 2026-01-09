const API_URL = process.env.REACT_APP_BACKEND_URL;

export const get_comboNumber_list = async (token) => {
    const response = await fetch(`${API_URL}/get-comboNumber-list`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        }
    });

    if (!response.ok) {
        throw new Error('Failed to fetch combo number list');
    }

    return await response.json();
};
