
import api from "../../services/api";

const businessService = {
  getAll: async () => {
    const response = await api.get("businesses/");
    return response.data;
  },

  getById: async (id) => {
    const response = await api.get(`businesses/${id}/`);
    return response.data;
  },

  create: async (businessData) => {
    const response = await api.post("businesses/", businessData);
    return response.data;
  },

  update: async (id, businessData) => {
    const response = await api.patch(`businesses/${id}/`, businessData);
    return response.data;
  },

  delete: async (id) => {
    await api.delete(`businesses/${id}/`);
  },
};

export default businessService;
