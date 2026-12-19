import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
export default defineConfig({
  plugins:[vue()],
  server:{port:5173,proxy:{'/api':{target:process.env.VITE_PROXY_TARGET || 'http://127.0.0.1:8000',changeOrigin:true}}},
  build:{rollupOptions:{output:{manualChunks(id){
    if(id.includes('node_modules')){
      if(id.includes('@element-plus/icons-vue')) return 'icons'
      if(id.includes('element-plus')) return 'element'
      return 'vendor'
    }
  }}}}
})
