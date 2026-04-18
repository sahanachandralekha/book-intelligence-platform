import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000/api",
});

export const fetchBooks = async () => {
  const response = await api.get("/books/");
  return response.data;
};

export const askQuestion = async (question) => {
  const response = await api.post("/ask-question/", { question });
  return response.data;
};

export const scrapeBooks = async (query = "fiction", limit = 10) => {
  const response = await api.post("/scrape-books/", { query, limit });
  return response.data;
};

export default api;
