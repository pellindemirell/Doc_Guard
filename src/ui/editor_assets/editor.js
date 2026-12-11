export default function ({data, parentElement, setStateValue}) {
  const root = parentElement.querySelector('.studio');
  const svg = root.querySelector('.canvas');
  const layer = root.querySelector('.boxes');
  const image = root.querySelector('.document-image');
  const list = root.querySelector('.field-list');
  const status = root.querySelector('.status');
  const W = data.width, H = data.height;
  const names = {tckn:'T.C. kimlik',iban_tr:'TR IBAN',phone_tr:'Telefon',email:'E-posta',manual:'Manuel'};
  const validations = {needs_review:'İnceleme gerekli',checksum_valid:'Checksum tutarlı',format_valid:'Biçim uygun',not_applicable:'Elle eklenen'};
  let detections = structuredClone(data.detections);
  let active = data.active_id && detections.some(d=>d.id===data.active_id) ? data.active_id : detections[0]?.id;
  let tool = root.dataset.tool || 'select';
  let gesture = null;
  let pending = false;
  root.setAttribute('aria-busy','false');
  for(const control of root.querySelectorAll('button,input'))control.disabled=false;
  const NS = 'http://www.w3.org/2000/svg';
  const input = name => root.querySelector(`input[name="${name}"]`);
  const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
  const current = () => detections.find(d=>d.id===active);
  const id = () => crypto.randomUUID();
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.style.aspectRatio = `${W}/${H}`;
  svg.dataset.tool = tool;
  image.setAttribute('width', W); image.setAttribute('height', H);
  image.setAttribute('href', data.image);

  function send() {
    if (pending) return;
    pending = true;
    root.setAttribute('aria-busy','true');
    for(const control of root.querySelectorAll('button,input'))control.disabled=true;
    status.textContent = 'Değişiklikler kaydediliyor…';
    setStateValue('event', {document_id:data.document_id, revision:data.revision,
      event_id:id(), detections, active_id:active || null});
  }
  function element(tag, attributes) {
    const node = document.createElementNS(NS, tag);
    for (const [key,value] of Object.entries(attributes)) node.setAttribute(key,String(value));
    return node;
  }
  function point(event) {
    const matrix = svg.getScreenCTM();
    if (!matrix) return null;
    const point = new DOMPoint(event.clientX,event.clientY).matrixTransform(matrix.inverse());
    const stable=v=>Math.abs(v-Math.round(v))<1e-7?Math.round(v):v;
    return {x:clamp(stable(point.x),0,W),y:clamp(stable(point.y),0,H)};
  }
  function syncInputs() {
    const box = current()?.boxes[0];
    for (const key of ['x','y','w','h']) input(key).disabled = !box || pending;
    root.querySelector('.apply').disabled = !box || pending;
    root.querySelector('.delete').disabled = !box || pending;
    if (box) {
      input('x').value=box.x1; input('y').value=box.y1;
      input('w').value=box.x2-box.x1; input('h').value=box.y2-box.y1;
      input('x').max=W-1; input('y').max=H-1; input('w').max=W; input('h').max=H;
    } else for (const key of ['x','y','w','h']) input(key).value='';
  }
  function drawBoxes() {
    layer.replaceChildren();
    const scale = svg.getScreenCTM()?.a || 1;
    const handleSize = 12/Math.max(.05,Math.abs(scale));
    detections.forEach((d,index)=>d.boxes.forEach((b,boxIndex)=>{
      const rect = element('rect', {x:b.x1,y:b.y1,width:b.x2-b.x1,height:b.y2-b.y1,
        class:`box${d.id===active?' active':''}${!d.selected?' excluded':''}`,
        'data-id':d.id,'data-box':boxIndex,tabindex:0,role:'button',
        'aria-label':`${names[d.kind]} alan ${index+1}${d.selected?' dahil':' hariç'}`});
      layer.append(rect);
      const label = element('text', {x:b.x1+4,y:Math.max(22,b.y1-7),class:'box-label'});
      label.textContent=String(index+1); layer.append(label);
      if(d.id===active) for(const [corner,x,y] of [['nw',b.x1,b.y1],['ne',b.x2,b.y1],['sw',b.x1,b.y2],['se',b.x2,b.y2]]) {
        layer.append(element('rect',{x:x-handleSize/2,y:y-handleSize/2,width:handleSize,height:handleSize,
          class:'handle','data-id':d.id,'data-box':boxIndex,'data-corner':corner,
          'aria-label':`Köşe ${corner}`}));
      }
    }));
  }
  function render() {
    drawBoxes(); list.replaceChildren();
    root.querySelector('.count').textContent=`${detections.filter(d=>d.selected).length} / ${detections.length}`;
    const filter=root.querySelector('.filter').value;
    detections.forEach((d,index)=>{
      if(filter!=='all' && d.kind!==filter) return;
      const row=document.createElement('div'); row.className=`field-row${d.id===active?' active':''}`;
      const check=document.createElement('input'); check.type='checkbox'; check.checked=d.selected;
      check.setAttribute('aria-label',`${names[d.kind]} alan ${index+1} sansüre dahil`);
      check.onchange=()=>{if(pending)return; d.selected=check.checked;render();send();};
      const button=document.createElement('button');button.type='button';
      button.setAttribute('aria-pressed',String(d.id===active));
      const title=document.createElement('span');title.textContent=`${names[d.kind]} · ${index+1}`;
      const subtitle=document.createElement('small');subtitle.textContent=validations[d.validation];
      button.append(title,subtitle);
      button.onclick=()=>{active=d.id;render();};
      row.append(check,button);list.append(row);
    });
    if(!detections.length){const text=document.createElement('p');text.className='muted';text.textContent='Henüz alan yok. Alan çiz veya sayısal alan ekle ile başlayın.';list.append(text);}
    syncInputs();
  }
  function selectTool(value) {
    tool=value; root.dataset.tool=value;svg.dataset.tool=value;
    for(const button of root.querySelectorAll('button[data-tool]')) button.setAttribute('aria-pressed',String(button.dataset.tool===value));
  }
  for(const button of root.querySelectorAll('button[data-tool]')) button.onclick=()=>selectTool(button.dataset.tool);
  selectTool(tool);
  root.querySelector('.filter').onchange=render;
  root.querySelector('.zoom').onchange=event=>{svg.style.width=`${event.target.value}%`;drawBoxes();};
  root.querySelector('.apply').onclick=()=>{
    if(pending || !current()) return;
    const [x,y,w,h]=['x','y','w','h'].map(key=>Number(input(key).value));
    if(![x,y,w,h].every(Number.isInteger)||x<0||y<0||w<1||h<1||x+w>W||y+h>H){status.textContent='Koordinatlar görüntü içinde, tam sayı ve pozitif boyutta olmalı.';return;}
    const next={x1:x,y1:y,x2:x+w,y2:y+h};
    const changed=JSON.stringify(current().boxes[0])!==JSON.stringify(next);
    current().boxes[0]=next;render();if(changed)send();
  };
  function remove() {
    if(pending || !current())return;
    detections=detections.filter(d=>d.id!==active);active=detections[0]?.id;render();send();
  }
  root.querySelector('.delete').onclick=remove;
  root.querySelector('.add-numeric').onclick=()=>{
    if(pending)return;
    active=id();detections.push({id:active,kind:'manual',source:'manual',validation:'not_applicable',selected:true,
      boxes:[{x1:Math.floor(W*.1),y1:Math.floor(H*.1),x2:Math.ceil(W*.3),y2:Math.ceil(H*.2)}]});render();send();
  };
  function down(event) {
    if(pending||event.button!==0)return;
    const p=point(event);if(!p)return;
    const target=event.target.closest('[data-id]');
    if(tool==='draw'){
      active=id();const box={x1:Math.floor(p.x),y1:Math.floor(p.y),x2:Math.ceil(p.x),y2:Math.ceil(p.y)};
      detections.push({id:active,kind:'manual',source:'manual',validation:'not_applicable',selected:true,boxes:[box]});
      gesture={mode:'draw',start:p,index:0};
    }else if(target){
      active=target.dataset.id;const index=Number(target.dataset.box);
      gesture={mode:target.dataset.corner?'resize':'move',corner:target.dataset.corner,start:p,index,
        original:{...current().boxes[index]}};
    }else{active=null;render();return;}
    svg.setPointerCapture(event.pointerId);event.preventDefault();render();
  }
  function move(event) {
    if(!gesture)return;
    const p=point(event);if(!p)return;
    let b;
    if(gesture.mode==='draw'){
      b={x1:Math.floor(Math.min(p.x,gesture.start.x)),y1:Math.floor(Math.min(p.y,gesture.start.y)),
         x2:Math.ceil(Math.max(p.x,gesture.start.x)),y2:Math.ceil(Math.max(p.y,gesture.start.y))};
    }else if(gesture.mode==='move'){
      const o=gesture.original,w=o.x2-o.x1,h=o.y2-o.y1;
      const x=clamp(Math.round(o.x1+p.x-gesture.start.x),0,W-w),y=clamp(Math.round(o.y1+p.y-gesture.start.y),0,H-h);
      b={x1:x,y1:y,x2:x+w,y2:y+h};
    }else{
      b={...gesture.original};
      if(gesture.corner.includes('w'))b.x1=clamp(Math.floor(p.x),0,b.x2-1);
      if(gesture.corner.includes('e'))b.x2=clamp(Math.ceil(p.x),b.x1+1,W);
      if(gesture.corner.includes('n'))b.y1=clamp(Math.floor(p.y),0,b.y2-1);
      if(gesture.corner.includes('s'))b.y2=clamp(Math.ceil(p.y),b.y1+1,H);
    }
    current().boxes[gesture.index]=b;drawBoxes();syncInputs();
  }
  function up(event) {
    if(!gesture)return;
    const b=current()?.boxes[gesture.index];
    const valid=b&&b.x1<b.x2&&b.y1<b.y2;
    const changed=valid&&(gesture.mode==='draw'||JSON.stringify(b)!==JSON.stringify(gesture.original));
    if(!valid)detections=detections.filter(d=>d.id!==active);
    gesture=null;
    if(svg.hasPointerCapture(event.pointerId))svg.releasePointerCapture(event.pointerId);
    render();if(changed)send();
  }
  function cancel(event) {
    if(!gesture)return;
    if(gesture.mode==='draw')detections=detections.filter(d=>d.id!==active);
    else if(current())current().boxes[gesture.index]=gesture.original;
    gesture=null;render();
  }
  function keydown(event) {
    if(['INPUT','SELECT','BUTTON'].includes(event.target.tagName))return;
    const target=event.target.closest('[data-id]');
    if(target)active=target.dataset.id;
    if(event.key==='Delete'||event.key==='Backspace'){event.preventDefault();remove();}
    else if(event.key==='Enter'||event.key===' '){event.preventDefault();render();}
    else if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)&&current()&&!pending){
      event.preventDefault();const b=current().boxes[0],w=b.x2-b.x1,h=b.y2-b.y1;
      const step=event.shiftKey?10:1;
      const x=clamp(b.x1+(event.key==='ArrowRight'?step:event.key==='ArrowLeft'?-step:0),0,W-w);
      const y=clamp(b.y1+(event.key==='ArrowDown'?step:event.key==='ArrowUp'?-step:0),0,H-h);
      current().boxes[0]={x1:x,y1:y,x2:x+w,y2:y+h};render();send();
    }
  }
  // Assign properties so repeated data renders cannot accumulate stale handlers.
  svg.onpointerdown=down;svg.onpointermove=move;
  svg.onpointerup=up;svg.onpointercancel=cancel;
  root.onkeydown=keydown;
  root.docguardObserver?.disconnect();
  const observer=new ResizeObserver(()=>drawBoxes());observer.observe(svg);
  root.docguardObserver=observer;
  image.onload=()=>drawBoxes();
  render();
  status.textContent='Koordinatlar orijinal görüntü pikselleridir.';
  return ()=>{
    observer.disconnect();
    if(svg.onpointerdown===down)svg.onpointerdown=null;
    if(svg.onpointermove===move)svg.onpointermove=null;
    if(svg.onpointerup===up)svg.onpointerup=null;
    if(svg.onpointercancel===cancel)svg.onpointercancel=null;
    if(root.onkeydown===keydown)root.onkeydown=null;
  };
}
