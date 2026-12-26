import {defineConfig} from 'vite'

export default defineConfig({
  server:{
    host:'127.0.0.1',
    watch:{ignored:['**/public/**','**/.work/**','**/blender_scripts/**','**/qa/**','**/references/**','**/illustrations/**','**/pilot/**','**/*.blend*','**/*.zip']},
    fs:{deny:['.env','.env.*','*.{crt,pem}','**/.git/**','**/.work/**','**/*.blend*','**/illustrations/**','**/qa/**','**/pilot/**','**/*.zip']}
  },
  build:{
    // The local WebGL renderer is bundled once, independently of the tournament logic.
    chunkSizeWarningLimit:740,
    rollupOptions:{output:{manualChunks:{engine:['three'],gltf:['three/addons/loaders/GLTFLoader.js']}}}
  }
})
