const themeButton=document.querySelector('.theme-toggle');
function updateThemeLabel(){const dark=document.documentElement.dataset.theme==='dark';themeButton.setAttribute('aria-label',`Switch to ${dark?'light':'dark'} theme`);themeButton.title=`Switch to ${dark?'light':'dark'} theme`;themeButton.setAttribute('aria-pressed',String(dark))}
themeButton.addEventListener('click',()=>{const theme=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=theme;try{localStorage.setItem('academic-theme',theme)}catch{}updateThemeLabel()});
updateThemeLabel();
const navLinks=[...document.querySelectorAll('nav a')];
const sections=navLinks.map(a=>document.querySelector(a.getAttribute('href'))).filter(Boolean);
function updateNavigation(){let current=sections[0];for(const section of sections){if(section.getBoundingClientRect().top<180)current=section}for(const a of navLinks){if(a.getAttribute('href')===`#${current.id}`)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current')}}
let scheduled=false;window.addEventListener('scroll',()=>{if(!scheduled){scheduled=true;requestAnimationFrame(()=>{updateNavigation();scheduled=false})}},{passive:true});updateNavigation();
