// Fills today's date into the About me masthead.
{
const d=new Date(), t=document.getElementById('today');
t.dateTime=d.toISOString().slice(0,10);
t.textContent=d.toLocaleDateString('en-CA',{weekday:'long',month:'long',day:'numeric',year:'numeric'});
}
