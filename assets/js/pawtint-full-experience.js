/* PawTint motion system — progressive enhancement, no external dependencies. */
(()=> {
 const reduced=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;
 const revealTargets=[
  ".pt-home .hero-grid > *",".pt-home .mascot-card",".pt-home #categories .category",
  ".pt-home .tool-card",".pt-id .hero",".pt-id .panel",
  ".pt-play .hero",".pt-play .birdy-guide",".pt-play .game",
  ".pt-pet-home .welcome",".pt-pet-home .house",".pt-pet-home .room",
  ".pt-pet-home .birdy-home",".pt-pet-home .reward"
 ];
 if(!reduced&&"IntersectionObserver" in window){
  const nodes=[...new Set(revealTargets.flatMap(sel=>[...document.querySelectorAll(sel)]))];
  nodes.forEach((el,i)=>{el.classList.add("pt-reveal");el.style.setProperty("--pt-order",String(i%5));});
  const observer=new IntersectionObserver(entries=>{
   entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add("pt-visible");observer.unobserve(entry.target)}});
  },{threshold:.12,rootMargin:"0px 0px -35px 0px"});
  nodes.forEach(el=>observer.observe(el));
 }else{
  document.querySelectorAll(revealTargets.join(",")).forEach(el=>el.classList.add("pt-visible"));
 }
 document.querySelectorAll(".pt-home .mascot-card,.pt-home .tool-card,.pt-play .game,.pt-pet-home .room,.pt-id .panel").forEach(el=>el.classList.add("pt-beam"));
 // Animate only real, locally stored reward values; never fabricate totals.
 const reward=document.querySelector(".pt-pet-home #reward-count");
 if(reward&&!reduced){
  const match=reward.textContent.match(/(\d+)/);
  if(match){
   const target=Number(match[1]);
   if(Number.isFinite(target)&&target>0){
    const prefix=reward.textContent.slice(0,match.index),suffix=reward.textContent.slice(match.index+match[1].length);
    const start=performance.now(),duration=650;
    const tick=now=>{const p=Math.min(1,(now-start)/duration);const n=Math.round(target*(1-Math.pow(1-p,3)));reward.textContent=prefix+n+suffix;if(p<1)requestAnimationFrame(tick)};
    reward.textContent=prefix+"0"+suffix;requestAnimationFrame(tick);
   }
  }
 }
})();
