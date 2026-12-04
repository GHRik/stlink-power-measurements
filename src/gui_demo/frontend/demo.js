// Synthetic frontend-only runs. No hardware API or result files are accessed.
let demoMode = false;

function demoTrace(seconds, repeat, board) {
  return Array.from({length: 601}, (_, index) => {
    const time = seconds * index / 600;
    const mean = (Math.floor(time / 5) % 2 ? .3 : 20) + repeat * .06 + board * .2;
    const peak = index === 0 ? 150 : mean + .2;
    return [time, mean, Math.max(0, mean - .2), peak];
  });
}

function demoReport(title, traces, seconds, voltage, statistics) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
  svg.setAttribute('viewBox', '0 0 1000 440');
  const node = (tag, attributes, text) => {
    const element = document.createElementNS(svg.namespaceURI, tag);
    Object.entries(attributes).forEach(([key, value]) => element.setAttribute(key, value));
    if (text !== undefined) element.textContent = text;
    svg.append(element);
    return element;
  };
  node('rect', {width:1000, height:440, fill:'#fff'});
  const label = (x,y,text,extra={}) => node('text', {x,y,fill:'#172538','font-family':'monospace','font-size':13,...extra}, text);
  label(500,25,`DEMO — SYNTHETIC DATA · ${title}`, {'text-anchor':'middle','font-size':17});
  const colors = ['#087e80','#c85142','#7658a6','#2c74ba','#bd7a00'];
  const means = traces.map(points => points.reduce((sum, point) => sum + point[1], 0) / points.length);
  if (!statistics) {
    const max = Math.max(...traces.map(points => Math.max(...points.map(point => point[3])))) * 1.1;
    for (let step=0; step<=4; step++) {
      const y=350-step*70;
      node('line', {x1:70,y1:y,x2:970,y2:y,stroke:'#d8e1eb'});
      label(60,y+4,(max*step/4).toFixed(1),{'text-anchor':'end'});
      label(70+step*225,375,(seconds*step/4).toFixed(1),{'text-anchor':'middle'});
    }
    traces.forEach((points, index) => {
      node('polyline', {points:points.map(point => `${70+point[0]/seconds*900},${350-point[1]/max*280}`).join(' '),
        fill:'none',stroke:colors[index%colors.length],'stroke-width':1.5});
      label(80+(index%10)*88,405+Math.floor(index/10)*15,`R${index+1}`,{fill:colors[index%colors.length]});
    });
    label(70,55,'Current [mA]'); label(900,395,'Time [s]');
  } else {
    [means, means.map(mean => mean/1000*voltage*seconds)].forEach((values, panel) => {
      const left=panel*490+65, max=Math.max(...values)*1.2 || 1;
      const y=value=>350-value/max*270;
      const average=values.reduce((a,b)=>a+b,0)/values.length;
      const sd=values.length>1 ? Math.sqrt(values.reduce((sum,value)=>sum+(value-average)**2,0)/(values.length-1)) : 0;
      label(left,60,panel ? 'Energy [J]' : 'Mean current [mA]');
      for(let step=0;step<=4;step++) {
        node('line',{x1:left,y1:y(max*step/4),x2:left+400,y2:y(max*step/4),stroke:'#d8e1eb'});
        label(left-8,y(max*step/4)+4,(max*step/4).toFixed(3),{'text-anchor':'end'});
      }
      values.forEach((value,index)=>node('circle',{cx:left+50+(index+1)/(values.length+1)*300,cy:y(value),r:4,fill:colors[index%colors.length]}));
      node('line',{x1:left+200,x2:left+200,y1:y(average-sd),y2:y(average+sd),stroke:'#172538','stroke-width':2});
      node('circle',{cx:left+200,cy:y(average),r:5,fill:'#172538'});
      label(left,390,`Mean ${average.toFixed(3)} · SD ${sd.toFixed(3)}`);
      label(left,414,`Min ${Math.min(...values).toFixed(3)} · Max ${Math.max(...values).toFixed(3)}`);
    });
  }
  return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(new XMLSerializer().serializeToString(svg));
}

async function showDemoReports(name, traces, config) {
  if(typeof window.pywebview?.api?.save_demo_result==='function') {
    const plots=[demoReport(name,traces,Number(config.seconds),Number(config.voltage),false),
                 demoReport(name,traces,Number(config.seconds),Number(config.voltage),true)];
    await window.pywebview.api.save_demo_result(name,traces,config,plots);
    await refreshResults();
    return;
  }
  const gallery=document.querySelector('#results-gallery');
  const day=new Date().toLocaleDateString('en-GB').replaceAll('/','.');
  let group=[...gallery.querySelectorAll('.result-day')].find(item=>item.dataset.day===day);
  if(!group) {
    group=document.createElement('section'); group.className='result-day'; group.dataset.day=day;
    const heading=document.createElement('h3'); heading.textContent=day; group.append(heading); gallery.prepend(group);
  }
  const card=document.createElement('details'); card.className='result-session'; card.dataset.name=`${name} ${day}`.toLowerCase();
  const heading=document.createElement('summary'); heading.textContent=`DEMO · ${name} · ${new Date().toLocaleTimeString('en-GB')}`;
  const plots=document.createElement('div'); plots.className='result-plots';
  for(const [label, statistics] of [['Current traces',false],['Summary statistics',true]]) {
    const source=demoReport(name,traces,Number(config.seconds),Number(config.voltage),statistics);
    const button=document.createElement('button'); button.type='button'; button.className='result-preview';
    const image=document.createElement('img'); image.src=source; image.alt=`DEMO ${label}`;
    const caption=document.createElement('span'); caption.textContent=label; button.append(image,caption);
    button.addEventListener('click',()=>{
      document.querySelector('#demo-report-image').src=source;
      document.querySelector('#demo-report-dialog').showModal();
    });
    plots.append(button);
  }
  card.append(heading,plots); group.prepend(card);
  document.querySelector('#results-note').textContent='Demo results only · synthetic data, not measurements. Click a preview to enlarge.';
  filterResults();
}

async function saveDemoCaptureResult(event) {
  const config = {...standaloneConfiguration(), seconds: event.seconds,
    voltage: event.voltage, repeats: event.repeats};
  await showDemoReports(event.name, event.traces, config);
}

async function seedDemoResults() {
  if(typeof window.pywebview?.api?.save_demo_result!=='function') return;
  document.querySelector('#results-note').textContent='Preparing synthetic demo results…';
  const config={seconds:100,voltage:3.3};
  for(const [name,scale] of [['idle',3],['delay',1],['deep_sleep',.03]]) {
    const traces=Array.from({length:3},(_,repeat)=>demoTrace(100,repeat+1,0).map(point=>
      [point[0],point[1]*scale,point[2]*scale,point[3]*scale]));
    await showDemoReports(name,traces,config);
  }
}

