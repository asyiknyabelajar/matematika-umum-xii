/* Pendamping Akademik - Simulasi Prediksi SAS Genap Matematika Umum XII.
   Tidak ditujukan sebagai ujian resmi berpengawasan: kunci tersedia di klien. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const STORAGE = 'pa-sas-mum-xii-session-v1';
  const CONFIG = {short:{pg:25,isian:5,minutes:75},standard:{pg:35,isian:5,minutes:90},intensive:{pg:40,isian:10,minutes:120}};
  const bank = new Map();
  let session=null,position=0,clock=null;
  const plain = s => String(s ?? '');
  const show = (id,yes=true) => {$(id).hidden=!yes;};
  const notify = (message,isError=false) => {const el=$('notice');el.textContent=message;el.classList.toggle('error',isError);el.hidden=!message;};
  const randomInt = n => {if(window.crypto?.getRandomValues){const a=new Uint32Array(1);window.crypto.getRandomValues(a);return a[0]%n;}return Math.floor(Math.random()*n);};
  function shuffled(xs){const out=xs.slice();for(let i=out.length-1;i>0;i--){const j=randomInt(i+1);[out[i],out[j]]=[out[j],out[i]];}return out;}
  function sampleSubset(array,n){if(array.length<n)throw new Error('Bank tidak mencukupi untuk kelompok yang dipilih.');return shuffled(array).slice(0,n);}
  function restore(){try{const x=JSON.parse(localStorage.getItem(STORAGE)||'null');return x && x.version===1 ? x:null;}catch{return null;}}
  function save(){if(!session)return;try{localStorage.setItem(STORAGE,JSON.stringify(session));}catch{notify('Penyimpanan browser tidak aktif. Hindari memuat ulang halaman selama ujian.');}}
  function clear(){try{localStorage.removeItem(STORAGE);}catch{}}
  function countByDifficulty(total){const easy=Math.round(total*.3),medium=Math.round(total*.5);return {mudah:easy,sedang:medium,sulit:total-easy-medium};}
  function choose(kind,total,scope){
    let out=[];
    const byChapter=scope==='all' ? [{'bab':'Kaidah Pencacahan','n':Math.round(total*.55)},{'bab':'Peluang','n':total-Math.round(total*.55)}] : [{bab:scope,n:total}];
    for(const {bab,n} of byChapter){
      const quota=countByDifficulty(n);
      for(const [difficulty,k] of Object.entries(quota)){
        const eligible=[...bank.values()].filter(x=>x.kind===kind && x.bab===bab && x.difficulty===difficulty);
        out.push(...sampleSubset(eligible,k));
      }
    }
    return shuffled(out);
  }
  function start(){
    const conf=CONFIG[$('preset').value];if(!conf)return;
    const scope=$('scope').value;
    const list=[...choose('pg',conf.pg,scope),...choose('isian',conf.isian,scope)];
    const options={};
    for(const q of list){if(q.kind==='pg')options[q.id]=shuffled([0,1,2,3,4]);}
    session={version:1,ids:list.map(q=>q.id),options,answers:{},flags:[],index:0,student:$('student').value.trim().slice(0,60),preset:$('preset').value,scope,started:Date.now(),deadline:Date.now()+conf.minutes*60000,done:false,result:null};
    save();openExam();
  }
  function activeQuestion(){return bank.get(session.ids[position]);}
  function openExam(){
    show('setup',false);show('result',false);show('exam');notify('');
    position=Math.min(Math.max(session.index||0,0),session.ids.length-1);
    $('examTitle').textContent=session.student?`Simulasi SAS Genap - ${session.student}`:'Simulasi SAS Genap';
    const cfg=CONFIG[session.preset];$('examSubtitle').textContent=`${cfg.pg} pilihan ganda + ${cfg.isian} isian · ${cfg.minutes} menit`;
    renderQuestion();renderNavigation();
    clearInterval(clock);clock=setInterval(tick,500);tick();
  }
  function tick(){
    if(!session||session.done)return;
    const remaining=Math.max(0,session.deadline-Date.now());
    const seconds=Math.ceil(remaining/1000);const mm=Math.floor(seconds/60),ss=seconds%60;
    $('timer').textContent=`${String(mm).padStart(2,'0')}:${String(ss).padStart(2,'0')}`;
    $('timer').classList.toggle('urgent',seconds<=300);
    if(remaining===0)finish(true);
  }
  function renderQuestion(){
    if(!session||session.done)return;
    session.index=position;save();const q=activeQuestion();if(!q)return;
    $('questionTitle').textContent=`Soal ${position+1} dari ${session.ids.length}`;
    $('questionStem').textContent=q.stem;
    $('questionType').textContent=q.kind==='pg'?'Pilihan ganda':'Isian singkat';
    $('questionChapter').textContent=q.bab==='Peluang'?'Bab 4 - Peluang':'Bab 3 - Kaidah Pencacahan';
    $('questionLevel').textContent=q.difficulty.charAt(0).toUpperCase()+q.difficulty.slice(1);
    const image=$('questionImage');
    if(q.image){image.src=q.image;image.alt=`Ilustrasi data soal ${q.id}: ${q.topic}`;image.hidden=false;}
    else{image.hidden=true;image.removeAttribute('src');}
    const answers=$('answers');answers.replaceChildren();
    if(q.kind==='pg'){
      session.options[q.id].forEach((originalIndex,displayIndex)=>{
        const label=document.createElement('label');label.className='option';
        const radio=document.createElement('input');radio.type='radio';radio.name='choice';radio.value=originalIndex;
        radio.checked=session.answers[q.id]===originalIndex;
        const letter=document.createElement('span');letter.className='letter';letter.textContent='ABCDE'[displayIndex]+'.';
        const text=document.createElement('span');text.textContent=q.options[originalIndex];
        label.append(radio,letter,text);radio.addEventListener('change',()=>{session.answers[q.id]=originalIndex;save();renderNavigation();});
        answers.append(label);
      });
    }else{
      const label=document.createElement('label');label.htmlFor='fillAnswer';label.className='muted small';
      label.textContent='Tulis jawaban angka, pecahan, atau desimal:';
      const input=document.createElement('input');input.id='fillAnswer';input.className='answer-input';input.type='text';input.inputMode='decimal';input.autocomplete='off';input.placeholder='Contoh: 7 atau 3/8';
      input.value=session.answers[q.id]??'';
      input.addEventListener('input',()=>{session.answers[q.id]=input.value;save();renderNavigation();});
      answers.append(label,input);
    }
    $('prevBtn').disabled=position===0;
    $('nextBtn').textContent=position===session.ids.length-1?'Ke nomor pertama':'Selanjutnya';
    const flagged=session.flags.includes(q.id);
    $('flagBtn').setAttribute('aria-pressed',String(flagged));
    $('flagBtn').textContent=flagged?'Hapus tanda ragu':'Tandai ragu';
  }
  function answered(q){const v=session.answers[q.id];return q.kind==='pg'?Number.isInteger(v):typeof v==='string'&&v.trim().length>0;}
  function renderNavigation(){
    if(!session||session.done)return;
    const nav=$('numberNav');nav.replaceChildren();
    session.ids.forEach((id,i)=>{
      const q=bank.get(id);const b=document.createElement('button');b.type='button';b.textContent=i+1;
      b.setAttribute('aria-label',`Soal ${i+1}${answered(q)?', sudah dijawab':''}${session.flags.includes(id)?', ditandai ragu':''}`);
      b.className=[answered(q)?'answered':'',session.flags.includes(id)?'flagged':'',position===i?'current':''].join(' ').trim();
      b.setAttribute('aria-current',position===i?'step':'false');
      b.addEventListener('click',()=>go(i));nav.append(b);
    });
    const total=session.ids.filter(id=>answered(bank.get(id))).length;
    $('answeredText').textContent=`${total} dari ${session.ids.length} dijawab`;
  }
  function go(i){if(!session||session.done)return;position=i;renderQuestion();renderNavigation();$('questionTitle').scrollIntoView({block:'start',behavior:'auto'});}
  function parseValue(value){
    let s=plain(value).trim().replace(/\s/g,'').replace(/−/g,'-').replace(',','.');
    if(!s)return null;
    let m=s.match(/^(-?\d+)\/(-?\d+)$/);
    if(m){const a=Number(m[1]),b=Number(m[2]);return b!==0? a/b:null;}
    if(!/^-?(?:\d+(?:\.\d*)?|\.\d+)$/.test(s))return null;
    return Number(s);
  }
  function isRight(q){
    const response=session.answers[q.id];
    if(q.kind==='pg')return response===q.correctIndex;
    const n=parseValue(response),k=parseValue(q.answer);
    return n!==null&&k!==null&&Math.abs(n-k)<=0.0005;
  }
  function report(){
    const questions=session.ids.map(id=>bank.get(id));const pg=questions.filter(q=>q.kind==='pg'),is=questions.filter(q=>q.kind==='isian');
    const pgCorrect=pg.filter(isRight).length,isCorrect=is.filter(isRight).length;
    const score=+((pgCorrect/pg.length)*70+(isCorrect/is.length)*30).toFixed(2);
    return {score,pgCorrect,pgTotal:pg.length,isCorrect,isTotal:is.length,answered:questions.filter(answered).length,total:questions.length,
      durationSeconds:Math.round((Math.min(Date.now(),session.deadline)-session.started)/1000)};
  }
  function finish(auto=false){
    if(!session||session.done)return;
    const unanswered=session.ids.filter(id=>!answered(bank.get(id))).length;
    if(!auto){const msg=unanswered?`Masih ada ${unanswered} soal belum dijawab. Kumpulkan sekarang?`:'Yakin ingin mengumpulkan jawaban sekarang?';if(!confirm(msg))return;}
    session.result=report();session.done=true;session.submitted=Date.now();save();
    clearInterval(clock);openResult(auto);
  }
  function openResult(auto=false){
    show('setup',false);show('exam',false);show('result');notify(auto?'Waktu habis. Jawaban telah dinilai otomatis.':'');
    const r=session.result;if(!r)return;
    $('scoreHeadline').textContent=plain(r.score).replace('.',',')+' / 100';
    $('scoreSummary').textContent=`${r.answered}/${r.total} soal dijawab. Skor dihitung dari 70% bagian pilihan ganda dan 30% bagian isian.`;
    $('scoreBreakdown').textContent=`Pilihan ganda benar: ${r.pgCorrect}/${r.pgTotal} · Isian benar: ${r.isCorrect}/${r.isTotal} · Durasi: ${Math.ceil(r.durationSeconds/60)} menit`;
    const review=$('review');review.replaceChildren();
    session.ids.forEach((id,i)=>{
      const q=bank.get(id);const ok=isRight(q);
      const article=document.createElement('article');article.className='review-item '+(ok?'correct':'wrong');
      const h=document.createElement('h4');h.textContent=`${i+1}. ${q.kind==='pg'?'Pilihan ganda':'Isian'} - ${ok?'Benar':'Perlu dipelajari'}`;
      const stem=document.createElement('p');stem.className='review-q';stem.textContent=q.stem;
      const chosen=document.createElement('p');const selected=session.answers[id];
      chosen.textContent='Jawaban Anda: '+(q.kind==='pg'?(Number.isInteger(selected)?q.options[selected]:'Tidak dijawab'):(plain(selected).trim()||'Tidak dijawab'));
      const key=document.createElement('p');key.textContent='Jawaban benar: '+(q.kind==='pg'?q.options[q.correctIndex]:q.answer);
      const expl=document.createElement('p');expl.textContent='Pembahasan: '+q.explanation;
      article.append(h,stem,chosen,key,expl);review.append(article);
    });
  }
  function exportCSV(){
    if(!session||!session.done)return;
    const r=session.result;
    const csv=(x)=>'"'+plain(x).replace(/"/g,'""')+'"';
    const rows=[['Nama',session.student||'-'],['Skor',String(r.score)],['PG benar',r.pgCorrect],['Isian benar',r.isCorrect],[],['Nomor','Kode','Jenis','Topik','Pertanyaan','Jawaban peserta','Jawaban benar','Status','Pembahasan']];
    session.ids.forEach((id,i)=>{
      const q=bank.get(id),a=session.answers[id];
      rows.push([i+1,id,q.kind,q.topic,q.stem,q.kind==='pg'?(Number.isInteger(a)?q.options[a]:''):a??'',q.kind==='pg'?q.options[q.correctIndex]:q.answer,isRight(q)?'Benar':'Belum tepat',q.explanation]);
    });
    const file='\uFEFF'+rows.map(row=>row.map(csv).join(';')).join('\r\n');
    const url=URL.createObjectURL(new Blob([file],{type:'text/csv;charset=utf-8'}));
    const a=document.createElement('a');a.href=url;a.download='hasil-sas-genap-matematika-umum-xii.csv';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }
  function initEvents(){
    $('startBtn').addEventListener('click',start);
    $('prevBtn').addEventListener('click',()=>go(Math.max(0,position-1)));
    $('nextBtn').addEventListener('click',()=>go((position+1)%session.ids.length));
    $('flagBtn').addEventListener('click',()=>{const id=activeQuestion().id;session.flags=session.flags.includes(id)?session.flags.filter(x=>x!==id):[...session.flags,id];save();renderQuestion();renderNavigation();});
    $('finishBtn').addEventListener('click',()=>finish(false));
    $('restartBtn').addEventListener('click',()=>{if(!confirm('Buat paket baru? Hasil sesi ini akan diganti di perangkat ini.'))return;clear();session=null;show('result',false);show('exam',false);show('setup');notify('');window.scrollTo({top:0,behavior:'auto'});});
    $('downloadBtn').addEventListener('click',exportCSV);
    $('printBtn').addEventListener('click',()=>window.print());
  }
  async function boot(){
    try{
      const response=await fetch('bank.json',{cache:'no-cache'});
      if(!response.ok)throw new Error(`HTTP ${response.status} saat memuat bank.json`);
      const data=await response.json();
      if(!data.questions||data.questions.length!==1000)throw new Error('Bank soal tidak lengkap (perlu 1.000 butir).');
      for(const q of data.questions)bank.set(q.id,q);
      const pg=data.questions.filter(q=>q.kind==='pg').length,isi=data.questions.filter(q=>q.kind==='isian').length;
      if(pg!==800||isi!==200)throw new Error('Komposisi bank soal tidak sesuai 800 PG dan 200 isian.');
      $('statPg').textContent=pg;$('statIs').textContent=isi;$('statImg').textContent=data.questions.filter(q=>q.image).length;
      initEvents();session=restore();
      if(session && session.ids.every(id=>bank.has(id))){session.done?openResult():openExam();}
      else{session=null;show('setup');notify('');}
    }catch(error){notify(`Gagal memuat bank soal: ${error.message}. Unggah seluruh folder sas-genap ke GitHub Pages. Jangan membuka file HTML menggunakan file://.`,true);}
  }
  boot();
})();
