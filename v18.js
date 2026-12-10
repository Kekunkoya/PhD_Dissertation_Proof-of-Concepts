/* HSAN PoC v18: (1) Yes/No answer for later housing-crisis flag at 30, 60, 90, 180, 365 days (best model: XGBoost baseline); (2) county HSAN card moved below the person-level results. */
(function(){
var YN=window.HSAN_YN,RES=document.getElementById('i14-result'),BLK=document.getElementById('i14-b');
if(!YN||!RES||!BLK){return}
var HZ=[30,60,90,180,365];
function $(id){return document.getElementById(id)}
function pc(x){return (100*x).toFixed(x<0.1?1:0)+'%'}
function pw(x){return Math.round(100*x)+'%'}
/* container for the Yes/No block: right after the two top blocks */
var blocks=BLK.parentNode,yn=document.createElement('div');yn.id='v18-yn';yn.className='v18-yn';
blocks.parentNode.insertBefore(yn,blocks.nextSibling);
/* move the county card to the very end of the Agency case view page (request 184) */
function placeCounty(){
 var c=$('v16-cty'),w=$('v16-wrap'),host=$('p-ind');if(!c||!host)return;
 if(c.parentNode!==host||c.nextElementSibling){host.appendChild(c);c.classList.add('v18-cty');c.style.marginTop='16px'}
 if(w&&!w.children.length&&w.parentNode)w.parentNode.removeChild(w);
}
function answers(L){
 var key=L.model==='full'?'full':'intake',M=YN.models[key],p={},ans={},any=false,first=null;
 HZ.forEach(function(h){p[h]=L.active[h];var hit=p[h]>=M[h].thr;if(hit&&!any){first=h}any=any||hit;ans[h]=any});
 return {key:key,M:M,p:p,ans:ans,first:first};
}
function render(){
 var L=window.HSAN_IND_LAST;if(!L||!L.active)return;
 var A=answers(L),full=A.key==='full',M=A.M,rows='',chips='';
 HZ.forEach(function(h){var y=A.ans[h],m=M[h];
  rows+='<tr><td>'+h+' days</td><td>'+pc(A.p[h])+'</td><td>'+pc(m.thr)+'</td><td><b class="'+(y?'v18-y':'v18-n')+'">'+(y?'Yes':'No')+'</b></td><td>'+pw(m.te_recall)+'</td><td>'+pw(m.te_precision)+'</td><td>'+(100*m.te_npv).toFixed(1)+'%</td></tr>';
  chips+='<div class="v18-chip '+(y?'y':'n')+'" role="img" aria-label="'+h+' days: '+(y?'Yes':'No')+'"><span>'+h+' days</span><b>'+(y?'Yes':'No')+'</b></div>'});
 var head=A.first==null?'<b class="v18-n">No</b> at every horizon (30 to 365 days). The chance stays under the cutoff each time.':'<b class="v18-y">Yes</b> from <b>'+A.first+' days</b> onward. The chance reaches the cutoff at '+A.first+' days, so the answer is Yes at '+A.first+' days and every longer horizon.';
 yn.innerHTML='<h4>Could this person face housing insecurity? Yes or No <span class="i14-tag">baseline model, not the HSAN score</span></h4>'+
 '<p class="i14-pred">'+head+'</p><div class="v18-chips">'+chips+'</div>'+
 '<table class="v16-tab"><thead><tr><th>Horizon</th><th>Chance</th><th>Cutoff</th><th>Answer</th><th>Caught</th><th>Yes right</th><th>No right</th></tr></thead><tbody>'+rows+'</tbody></table>'+
 '<p class="note"><b>Test columns (2025 to 2026):</b> Caught = share of later flagged contacts that got Yes. Yes right = share of Yes answers followed by a flag. No right = share of No answers not followed by a flag.</p>'+
 '<p class="note"><b>What Yes means:</b> the best model (XGBoost; '+(full?'full-history, because the contact-history fields are on and the county is in the Housing Agency data':'intake-only, because the contact-history fields are off or the county is not in the Housing Agency data')+') puts the chance of a later Housing Agency contact with a housing-crisis referral flag (homeless services, eviction prevention, unstable housing or utility crisis) at or above a cutoff. Yes is a flag for staff follow-up, not a diagnosis.</p>'+
 '<p class="note"><b>How the cutoff was set:</b> on the 2024 validation period, the lowest chance that still catches at least 65 percent of later flagged contacts. The right-hand columns show how it performed on the 2025 to 2026 test. Once a horizon says Yes, longer horizons also say Yes.</p>'+
 '<p class="note"><b>Limits:</b> in the test, only about '+pw(M[90].te_precision)+' of Yes answers at 90 days were followed by a recorded flag (flag rate '+pc(M[90].base_te)+'), so most Yes answers are not followed by a flag. A No at 90 days was right '+(100*M[90].te_npv).toFixed(1)+'% of the time. The label is a recorded referral flag, not confirmed homelessness, and people who never return are not seen. Human review is always required.</p>';
 /* strip chip */
 var st=$('i14-strip');if(st&&!$('v18-s')){var d=document.createElement('div');d.id='v18-s';d.className='i14-s1';
  d.innerHTML='<span class="i14-sl">Housing insecurity flag, Yes or No</span>'+HZ.map(function(h){return '<span class="v18-mini '+(A.ans[h]?'y':'n')+'">'+h+'d '+(A.ans[h]?'Yes':'No')+'</span>'}).join(' ');st.appendChild(d)}
 else if(st&&$('v18-s')){$('v18-s').innerHTML='<span class="i14-sl">Housing insecurity flag, Yes or No</span>'+HZ.map(function(h){return '<span class="v18-mini '+(A.ans[h]?'y':'n')+'">'+h+'d '+(A.ans[h]?'Yes':'No')+'</span>'}).join(' ')}
 placeCounty();
}
var busy=false;
function run(){if(busy)return;busy=true;try{render()}catch(e){console.error(e)}busy=false}
new MutationObserver(run).observe(BLK,{childList:true,subtree:true,characterData:true});
var st0=$('i14-strip');if(st0)new MutationObserver(function(){if(!$('v18-s'))run()}).observe(st0,{childList:true});
run();setTimeout(run,0);setTimeout(run,300);
/* Developer tab section 14 */
var DV=$('p-dev');
if(DV){
 var t='<table class="v16-tab"><thead><tr><th>Model</th>'+HZ.map(function(h){return '<th>'+h+' d cutoff</th><th>'+h+' d share Yes</th><th>'+h+' d recall</th><th>'+h+' d precision</th>'}).join('')+'</tr></thead><tbody>';
 var nm={full:'Full-history XGBoost',intake:'Intake-only XGBoost'};
 ['full','intake'].forEach(function(k){t+='<tr><td>'+nm[k]+'</td>'+HZ.map(function(h){var m=YN.models[k][h];return '<td>'+pc(m.thr)+'</td><td>'+(100*m.te_share).toFixed(1)+'%</td><td>'+pw(m.te_recall)+'</td><td>'+pw(m.te_precision)+'</td>'}).join('')+'</tr>'});
 t+='</tbody></table>';
 var t2='<table class="v16-tab"><thead><tr><th>Horizon</th><th>Test flag rate</th><th>Test AUC full</th><th>Test AUC intake</th><th>Specificity full</th><th>NPV full</th></tr></thead><tbody>';
 HZ.forEach(function(h){var f=YN.models.full[h],i=YN.models.intake[h];t2+='<tr><td>'+h+' d</td><td>'+pc(f.base_te)+'</td><td>'+f.test_auc.toFixed(3)+'</td><td>'+i.test_auc.toFixed(3)+'</td><td>'+(100*f.te_specificity).toFixed(1)+'%</td><td>'+(100*f.te_npv).toFixed(1)+'%</td></tr>'});
 t2+='</tbody></table>';
 DV.insertAdjacentHTML('beforeend','<hr style="margin:28px 0"><h3 id="sec-yn-dev">14. Yes or No answer at 30, 60, 90, 180 and 365 days (v18)</h3>'+
 '<p class="note"><b>Outcome:</b> a later Housing Agency contact with any housing-crisis referral flag (homeless services, eviction prevention, unstable housing, utility crisis) within the horizon. This is the any-crisis label of section 12, a recorded flag and not confirmed housing insecurity.</p>'+
 '<p class="note"><b>Best model:</b> XGBoost was the best of the baselines tested in section 12 (full-history AUC 0.916, 0.913, 0.910, 0.900, 0.873 at 30, 60, 90, 180, 365 days). It is a baseline, not the HSAN score. The person-level STGNN + opinion-dynamics model is not built.</p>'+
 '<p class="note"><b>Cutoff rule:</b> '+YN.rule+' The same rule is used for both models and all horizons. Yes at a shorter horizon carries forward to longer horizons.</p>'+
 '<h4>Cutoff and test performance of the Yes rule (2025 to 2026 test)</h4>'+t+
 '<h4>Test flag rate and discrimination</h4>'+t2+
 '<ul><li>The Yes rule trades precision for recall: it catches about 64 to 81 percent of later flagged contacts (full-history) but only about 18 to 23 percent of Yes answers are followed by a flag. The proposal target of precision above 0.60 is not met by this rule.</li>'+
 '<li>The cutoff comes from the train-to-2023 model. The deployed trees were refit on all contacts with complete follow-up, so the share marked Yes can differ slightly from the test table.</li>'+
 '<li>Age, gender, race and ethnicity, veteran status and language are never model inputs. Region differences in recording practice carry into the answer (see section 13).</li>'+
 '<li>Human review is always required. The Yes or No is for planning follow-up, not for eligibility or case decisions.</li></ul>')}
})();

/* ---------- v18: Household app top card = household score + Yes/No answer (replaces the county card at the top) ---------- */
(function(){
var top=document.getElementById('v17-app-top');if(!top||!top.firstElementChild)return;
var box=document.createElement('div');box.id='v18-hh';box.className='v18-hh';box.setAttribute('aria-live','polite');top.firstElementChild.appendChild(box);
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
/* Cutoff: 70th percentile (set before testing; also used for the rental-help suggestion). Counts from the PA + NY renter bands in the app (n = 7,047; 771 behind): 70th and above holds 541 of 771 behind (recall 70%), 2,114 renters (precision 26%); below the 70th, 4,933 renters with 230 behind (95% not behind). */
var CUT=70,REC=70,PRE=26,NPV=95;
function lik(p){return p>=90?['High','#b91c1c']:p>=70?['Elevated','#b45309']:p>=50?['Moderate','#a16207']:['Lower','#166534']}
function draw(){
 var L=window.HH_LAST;if(!L){box.innerHTML='';return}
 var p=L.pct,yes=p>=CUT,lk=lik(p),few=L.answered<6;
 box.innerHTML='<div class="v18-hhcard"><h3 style="margin:0 0 6px">Your household result <span class="i14-tag">household level, public survey data</span></h3>'+
 '<div class="v18-hhgrid"><div><span class="v18-lab">Household HSAN score</span><div class="v18-bigs" style="color:'+lk[1]+'">'+p+' <span>/ 100</span></div><span class="note">Percentile among Pennsylvania and New York renters. 100 = most like renters who are behind on rent.</span></div>'+
 '<div><span class="v18-lab">Likelihood of facing housing insecurity</span><div class="v18-bigs" style="color:'+lk[1]+'">'+lk[0]+'</div><span class="note">'+Math.round(100*L.rate)+'% of PA and NY renters in the '+L.lo+'th to '+L.hi+'th band were behind on rent.</span></div>'+
 '<div><span class="v18-lab">Could your household face housing insecurity?</span><div class="v18-bigs '+(yes?'v18-y':'v18-n')+'">'+(yes?'Yes':'No')+'</div><span class="note">Yes = score at or above the '+CUT+'th percentile.</span></div></div>'+
 (few?'<p class="note"><b>Few answers:</b> only '+L.answered+' of '+L.total+' items are answered, so skipped items use the typical answer and this result is less reliable.</p>':'')+
 '<p class="note"><b>What this is:</b> a household-level lookalike score from public Census Household Pulse Survey answers. "Housing insecurity" here means being behind on rent, as reported in the survey. It is a snapshot, not a 30-day, 60-day or 90-day forecast: the survey has no follow-up, so a chance within a set number of days cannot be given. The percentage shown is the observed share in the score band, not a probability for this household.</p>'+
 '<p class="note"><b>Limits:</b> the '+CUT+'th-percentile cutoff caught about '+REC+'% of renters who were behind on rent, but only about '+PRE+'% of Yes answers were behind, and about '+NPV+'% of No answers were not. Error rates differ by group. Not a diagnosis or a decision. A trained person should review any result. Nothing you enter is stored or sent.</p></div>'}
document.addEventListener('hh-render',draw);draw();setTimeout(draw,0);
})();


/* ---- request 183: lookalike profile and limits moved to the end of the Household page ---- */
(function(){
 var bot=document.getElementById('v17-app-bottom');if(!bot||!window.HH_END)return;
 var box=document.getElementById('v18-hh-end');
 if(!box){box=document.createElement('div');box.id='v18-hh-end';box.className='card';box.style.marginTop='16px';bot.appendChild(box)}
 function fill(){box.innerHTML=window.HH_END()}
 document.addEventListener('hh-render',fill);fill();
})();
