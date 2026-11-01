export const APP_VERSION='2026.11.01.25';
export async function checkAppUpdate(fetcher=fetch){
 const response=await fetcher('/app-version.json?t='+Date.now(),{cache:'no-store',credentials:'same-origin'});
 if(!response.ok||response.redirected)return null;
 const data=await response.json();
 return typeof data.version==='string'&&/^\d{4}\.\d{2}\.\d{2}\.\d+$/.test(data.version)&&data.version!==APP_VERSION?data.version:null;
}
export function reloadUrl(href,version=APP_VERSION){const url=new URL(href);url.searchParams.set('app_reload',String(Date.now()));url.searchParams.set('app_version',version);return url.href;}
