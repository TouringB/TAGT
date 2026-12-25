import axios from 'axios'

// current url, used so when deployed it can be changed accordingly
const httpURL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// CampaignDashboardView APIs

// Grabs all campaigns that the user is involved in
export const getCampaigns = async (token) => {
    const response = await axios.get(`${httpURL}/campaign-dashboard/`, {
        headers: { 
            Authorization: `Bearer ${token}`,
        },
    });

    return response.data;
}

// Creates a Campaign that the user is the 'DUNGEON MASTER'
export const createCampaign = async (title, description, token) => {
    const response = await axios.post(`${httpURL}/create-campaign/`, {
        title: title,
        description: description
    }, {
        headers: {
            Authorization: `Bearer ${token}`,
        },
    });

    return response.data;
}

// Deletes a Campaign that the user is the 'DUNGEON MASTER' or removes if user is 'PLAYER'
export const deleteCampaign = async (title, role, campaignID, token) => {
    await axios.post(`${httpURL}/delete-campaign/${campaignID}/`, {
        title: title,
        role: role
    }, {
        headers: {
            Authorization: `Bearer ${token}`,
        },
    });
}