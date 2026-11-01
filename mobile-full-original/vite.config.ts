import {defineConfig} from 'vite';
import {resolve} from 'node:path';
import vinext from 'vinext';
import {cloudflare} from '@cloudflare/vite-plugin';
// Build-only preview. Never deploy this isolated development copy onto the live site.
export default defineConfig({
  // Vite 8 Rolldown does not resolve the Tailwind CSS v4 bare PostCSS import by default.
  resolve:{alias:[{find:/^tailwindcss$/,replacement:resolve(process.cwd(),'node_modules/tailwindcss/index.css')}]},
  // cloudflare:workers is a workerd-native module; it must remain external at build time.
  build:{rolldownOptions:{external:['cloudflare:workers']}},
  plugins:[vinext(),cloudflare({viteEnvironment:{name:'rsc',childEnvironments:['ssr']}})],
});
