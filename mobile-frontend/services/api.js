let API_URL = "http://127.0.0.1:5000/"; // production

if (__DEV__) {

  const ENV = "local"; 
  // change to: "local" | "ngrok" | "codespace"

  const URLS = {
    local: "http://10.58.95.32:5000/",
    ngrok: "https://a4a8-2409-40f4-a9-b893-c487-8db0-d29a-ed61.ngrok-free.app/",
    codespace: "https://5000-yourname.app.github.dev/"
  };

  API_URL = URLS[ENV];
}

export default API_URL;