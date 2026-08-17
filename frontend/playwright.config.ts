import {defineConfig,devices} from "@playwright/test";
export default defineConfig({testDir:"./e2e",timeout:45000,use:{baseURL:"http://127.0.0.1:3000",trace:"retain-on-failure"},webServer:[{command:"cd ../backend && ../.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000",url:"http://127.0.0.1:8000/api/health",reuseExistingServer:true},{command:"npm run dev -- --hostname 127.0.0.1",url:"http://127.0.0.1:3000",reuseExistingServer:true}],projects:[{name:"chromium",use:{...devices["Desktop Chrome"]}}]});

