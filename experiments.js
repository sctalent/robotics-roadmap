/* Each plotting function draws in model coordinates; the readout carries the same result in text. */
(() => {
  const rad = angle => angle * Math.PI / 180;
  const teal = "#087963", amber = "#9c570a", slate = "#657d89";
  function axes(canvas, xmin, xmax, ymin, ymax, xlabel, ylabel) {
    const ctx = canvas.getContext("2d");
    const width = canvas.width, height = canvas.height;
    const geometry = ["x (m)", "column"].includes(xlabel);
    const sx = (width-100)/(xmax-xmin), sy = (height-80)/(ymax-ymin);
    const horizontal = geometry ? Math.min(sx,sy) : sx;
    const vertical = geometry ? Math.min(sx,sy) : sy;
    const px = x => width/2 + (x-(xmin+xmax)/2)*horizontal;
    const py = y => height/2 - (y-(ymin+ymax)/2)*vertical;
    ctx.clearRect(0,0,width,height);
    function line(points, color, size=3) {
      ctx.strokeStyle = color;
      ctx.lineWidth = size;
      ctx.beginPath();
      points.forEach(([x,y],i) => i ? ctx.lineTo(px(x),py(y)) : ctx.moveTo(px(x),py(y)));
      ctx.stroke();
    }
    function dot(x,y,color) {
      ctx.fillStyle = color;
      ctx.beginPath(); ctx.arc(px(x),py(y),4,0,2*Math.PI); ctx.fill();
    }
    ctx.font = "14px system-ui";
    ctx.fillStyle = "#293d46";
    ctx.fillText(ylabel, 4, 17); ctx.fillText(xlabel, width-104, height-5);
    line([[xmin,0],[xmax,0]],slate,1);
    line([[0,ymin],[0,ymax]],slate,1);
    ctx.fillText(String(ymax), px(0)+4, py(ymax)+4);
    ctx.fillText(String(ymin), px(0)+4, py(ymin)+12);
    ctx.fillText(String(xmax), px(xmax)-8, py(0)+17);
    return {line,dot};
  }
  const experiments = {
    frames(canvas, [yaw]) {
      const x = 0.2+Math.cos(rad(yaw)), y = Math.sin(rad(yaw));
      const plot = axes(canvas,-1.2,1.3,-1.2,1.2,"x (m)","y (m)");
      plot.line([[0,0],[0.2,0]],amber,5); plot.line([[0.2,0],[x,y]],teal); plot.dot(x,y,teal);
      return `Wall return in base coordinates: x = ${x.toFixed(3)} m, y = ${y.toFixed(3)} m.`;
    },
    arm(canvas,[shoulder,elbow]) {
      const x1=0.3*Math.cos(rad(shoulder)), y1=0.3*Math.sin(rad(shoulder));
      const x=x1+0.3*Math.cos(rad(shoulder+elbow)), y=y1+0.3*Math.sin(rad(shoulder+elbow));
      const plot=axes(canvas,-0.65,0.65,-0.65,0.65,"x (m)","y (m)");
      const boundary = Array.from({length:121},(_,i)=>[0.6*Math.cos(rad(i*3)),0.6*Math.sin(rad(i*3))]);
      plot.line(boundary,slate,1); plot.line([[0,0],[x1,y1],[x,y]],teal,5); plot.dot(x1,y1,amber);
      return `Tool: (${x.toFixed(3)}, ${y.toFixed(3)}) m. Distance from base: ${Math.hypot(x,y).toFixed(3)} m. Workspace radius: 0.600 m.`;
    },
    drift(canvas,[bias,time]) {
      const plot=axes(canvas,0,60,-60,60,"time (s)","yaw error (degrees)");
      plot.line([[0,0],[time,bias*time]],teal); plot.dot(time,bias*time,teal);
      return `Stationary reference: 0°. Integrated yaw error at ${time} s: ${(time*bias).toFixed(1)}°.`;
    },
    control(canvas,[gain,load,limit]) {
      let speed=0, command=0, clipped=0;
      const response=[], effort=[];
      for(let tick=0;tick<=150;tick++) {
        const requested=gain*(1-speed);
        command=Math.max(-limit,Math.min(limit,requested));
        response.push([tick*0.02,speed]); effort.push([tick*0.02,command]);
        if (command!==requested) clipped++;
        if(tick<150) speed+=0.02*(command-speed-load)/0.4;
      }
      const plot=axes(canvas,0,3,-0.5,2,"time (s)","speed / equivalent input (m/s)");
      plot.line([[0,1],[3,1]],slate,1); plot.line(response,teal); plot.line(effort,amber);
      return `At 3 s: speed ${speed.toFixed(3)} m/s, command ${command.toFixed(3)} m/s equivalent. Limited on ${clipped} of 151 samples. Target 1 m/s.`;
    },
    path(canvas,[gap]) {
      const plot=axes(canvas,-0.5,6.5,-0.5,4.5,"column","row");
      for(let x=0;x<7;x++) for(let y=0;y<5;y++) plot.dot(x,y,(x===3 && y!==gap)?amber:"#d1dfdb");
      const queue=[[0,2,[[0,2]]]], visited=new Set(["0,2"]);
      let route=[];
      for(let head=0;head<queue.length;head++){
        const [x,y,steps]=queue[head];
        if(x===6&&y===2){route=steps;break;}
        for(const [dx,dy] of [[1,0],[0,1],[-1,0],[0,-1]]){
          const nx=x+dx,ny=y+dy, key=nx+","+ny;
          if(nx<0||nx>6||ny<0||ny>4||(nx===3&&ny!==gap)||visited.has(key))continue;
          visited.add(key);queue.push([nx,ny,[...steps,[nx,ny]]]);
        }
      }
      if(route.length) plot.line(route,teal);
      plot.dot(0,2,teal);plot.dot(6,2,teal);
      return route.length?`Shortest route: ${route.length-1} moves from (0, 2) to (6, 2), through row ${gap}.`:"No route. All five cells in the wall are occupied.";
    }
  };
  document.querySelectorAll("[data-experiment]").forEach(panel=>{
    const controls=[...panel.querySelectorAll("input[type=range]")];
    function render() {
      controls.forEach(input=>{input.nextElementSibling.textContent=input.value;});
      panel.querySelector(".experiment-reading").textContent=experiments[panel.dataset.experiment](
        panel.querySelector("canvas"), controls.map(input=>Number(input.value)));
    }
    panel.addEventListener("input",render);
    panel.querySelector("button").addEventListener("click",()=>{
      controls.forEach(input=>{input.value=input.defaultValue;});render();
    });
    panel.hidden=false;render();
  });
})();
