// Hash router: #about, #experience, #projects, #writing, #writing-<section>, #contact, #article/<id>.
{
const pages=['about','experience','projects','writing','writing-tech','writing-culture','writing-commonplace','contact','article'], links=document.querySelectorAll('nav a[data-page]');
const artDates={'tech-1':'2026-11-30','tech-2':'2026-09-14','culture-1':'2026-10-22','culture-2':'2026-07-03','commonplace-1':'2026-12-08','commonplace-2':'2026-08-19'};
function show(){
  const h=location.hash.slice(1), art=h.startsWith('article/')?h.slice(8):null;
  const id=art&&artDates[art]?'article':(pages.includes(h)&&h!=='article'?h:'about');
  if(id==='article'){const t=document.getElementById('artdate'), iso=artDates[art]; t.dateTime=iso;
    t.textContent=new Date(iso+'T12:00').toLocaleDateString('en-CA',{month:'long',day:'numeric',year:'numeric'});}
  const navId=id.startsWith('writing')||id==='article'?'writing':id;
  if(id==='article') document.querySelector('#article .back').setAttribute('href','#writing-'+art.split('-')[0]);
  const rb=document.getElementById('roll'); if(rb) rb.hidden=id==='article';
  pages.forEach(p=>{document.getElementById(p).hidden=p!==id;});
  links.forEach(a=>{if(a.dataset.page===navId)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  document.title={experience:'Experience \u00b7 Sumedh Gadepalli',projects:'Projects \u00b7 Sumedh Gadepalli',writing:'Writing \u00b7 Sumedh Gadepalli',contact:'Contact \u00b7 Sumedh Gadepalli','writing-tech':'Technical Writing \u00b7 Sumedh Gadepalli','writing-culture':'Culture \u00b7 Sumedh Gadepalli','writing-commonplace':'Commonplace \u00b7 Sumedh Gadepalli',article:'Placeholder Title \u00b7 Sumedh Gadepalli'}[id]||'The Sumedh Journal';
  scrollTo(0,0);
  if(id==='about') requestAnimationFrame(()=>dispatchEvent(new Event('resize')));
}
addEventListener('hashchange',show); show();
}
