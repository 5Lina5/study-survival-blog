self.addEventListener('install', e=>self.skipWaiting());
self.addEventListener('activate', e=>self.clients.claim());
self.addEventListener('message', e=>{
  const data=e.data||{};
  if(data.type==='notify'){
    self.registration.showNotification(data.title||'StudyMate China',{body:data.body||'Study reminder',icon:'/static/images/favicon.svg',badge:'/static/images/favicon.svg'});
  }
});
