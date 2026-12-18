/* Standalone Lovelace card. No external dependencies or pairing credentials. */
class MidnightBeamCard extends HTMLElement {
  static getConfigElement() { return document.createElement("midnightbeam-card-editor"); }
  static getStubConfig() { return {}; }
  setConfig(config) {
    this.config = {...config};
    this._resolvedDevice = null;
    if (!this.shadowRoot) this.attachShadow({mode:"open"});
    this.render();
    if (this._hass) this.sync();
  }
  getCardSize(){ return 7; }
  set hass(hass){
    const locale=(hass.language||"en").toLowerCase().startsWith("he")?"he":"en";
    const changed=this._locale!==locale; this._locale=locale; this._hass=hass;
    if(this.shadowRoot && this.config) { if(changed)this.render(); this.resolveDevice(); this.sync(); }
  }
  async resolveDevice(){
    const id=this.config.device_id;
    if(!id || this._resolvedDevice===id || this._resolving) return;
    this._resolving=true;
    try {
      const [devices,entities]=await Promise.all([this._hass.callWS({type:"config/device_registry/list"}),this._hass.callWS({type:"config/entity_registry/list"})]);
      if(this.config.device_id!==id) return;
      const device=devices.find(d=>d.id===id && d.identifiers.some(i=>i[0]==="midnightbeam"));
      const entry=device?.identifiers.find(i=>i[0]==="midnightbeam")?.[1];
      if(!entry) throw new Error("MidnightBeam device not found");
      const find=(key)=>entities.find(e=>e.device_id===id && e.platform==="midnightbeam" && e.unique_id===`${entry}_${key}`)?.entity_id;
      Object.assign(this.config,{entry_id:entry,brightness:find("bright"),warm:find("red"),temperature:find("temp"),power:find("filter")});
      this._resolvedDevice=id; this.sync();
    } catch(e){this.shadowRoot.querySelector(".status").textContent="Select a MidnightBeam device in card settings.";}
    finally{this._resolving=false;}
  }
  t(key){
    const text={
      en:{title:"TV Brightness",brightness:"Screen brightness",warm:"Warm filter",temperature:"Color temperature",caption:"Illustration of the filter effect",power:"Toggle filter",day:"Day",evening:"Evening",night:"Night",error:"Error sending command: "},
      he:{title:"בהירות הטלוויזיה",brightness:"בהירות המסך",warm:"גוון חם",temperature:"טמפרטורת צבע",caption:"המחשה של השפעת הפילטר",power:"הפעלת פילטר",day:"יום",evening:"ערב",night:"לילה",error:"שגיאה בשליחת הפקודה: "}
    };
    return text[this._locale || "en"][key];
  }
  render(){
    const rows = [
      ["brightness",this.t("brightness"),"mdi:brightness-6",5,100,1,"%"],
      ["warm",this.t("warm"),"mdi:weather-sunset",0,100,1,"%"],
      ["temperature",this.t("temperature"),"mdi:thermometer",1000,6500,100,"K"]
    ];
    this.shadowRoot.innerHTML = `
      <style>
        :host{display:block} ha-card{padding:18px;border-radius:18px;box-sizing:border-box;color:var(--primary-text-color);font-family:inherit}
        .head,.label{display:flex;align-items:center;gap:9px;justify-content:space-between}
        .heading{display:flex;align-items:center;gap:9px;font-size:18px;font-weight:650}
        button{font:inherit;color:inherit;cursor:pointer} button:disabled,input:disabled{opacity:.45;cursor:not-allowed}
        .power{width:42px;height:42px;border-radius:50%;border:1px solid var(--divider-color);background:transparent;display:grid;place-items:center}
        .power.active{background:var(--primary-color);color:var(--text-primary-color,#fff);border-color:transparent}
        .tv-wrap{padding:14px 12px 5px;max-width:510px;margin:auto}
        .tv{position:relative;overflow:hidden;aspect-ratio:16/9;border:7px solid #25272b;border-radius:9px;background:linear-gradient(#5e9bd5,#e8d0a6);box-shadow:0 5px 18px #0004}
        .sun{position:absolute;width:11%;aspect-ratio:1;right:16%;top:14%;border-radius:50%;background:#fff0b9}
        .mountain{position:absolute;inset:0;background:#526c81;clip-path:polygon(0 83%,24% 22%,51% 71%,69% 37%,100% 94%,100% 100%,0 100%)}
        .snow{position:absolute;inset:0;background:#e6eef3;clip-path:polygon(13% 48%,24% 22%,35% 48%,25% 40%,20% 47%,18% 42%)}
        .field{position:absolute;inset:0;background:#426c59;clip-path:polygon(0 78%,24% 64%,53% 83%,74% 65%,100% 78%,100% 100%,0 100%)}
        .filter,.dim{position:absolute;inset:0;pointer-events:none}.dim{background:#000}
        .stand{height:10px;width:25%;margin:auto;background:#35383c;clip-path:polygon(25% 0,75% 0,100% 100%,0 100%)}
        .caption{font-size:11px;color:var(--secondary-text-color);text-align:center;margin:5px 0 16px}
        .control{margin:16px 0}.label{font-size:14px}.label span:first-child{display:flex;align-items:center;gap:7px}
        output{font-weight:650;direction:ltr;font-variant-numeric:tabular-nums}
        input[type=range]{width:100%;margin:9px 0 0;accent-color:var(--primary-color);height:22px;cursor:pointer;direction:ltr}
        .presets{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:14px}
        .preset{display:flex;align-items:center;justify-content:center;gap:5px;padding:11px 3px;border:1px solid var(--divider-color);border-radius:10px;background:transparent}
        .preset:hover{background:var(--secondary-background-color)}ha-icon{--mdc-icon-size:21px}
        .status{font-size:12px;color:var(--error-color,#db4437);margin-top:9px;min-height:1em}
      </style>
      <ha-card dir="${this._locale === "he" ? "rtl" : "ltr"}">
        <div class="head"><div class="heading"><ha-icon icon="mdi:television"></ha-icon>${this.t("title")}</div><button id="power" class="power" aria-label="${this.t("power")}" aria-pressed="false"><ha-icon icon="mdi:power"></ha-icon></button></div>
        <div class="tv-wrap"><div class="tv" aria-hidden="true"><div class="sun"></div><div class="mountain"></div><div class="snow"></div><div class="field"></div><div class="filter"></div><div class="dim"></div></div><div class="stand"></div></div>
        <div class="caption">${this.t("caption")}</div>
        ${rows.map(([key,title,icon,min,max,step,unit])=>`<div class="control"><label class="label" for="${key}"><span><ha-icon icon="${icon}"></ha-icon>${title}</span><output id="${key}-value">—</output></label><input id="${key}" type="range" min="${min}" max="${max}" step="${step}" data-unit="${unit}" aria-label="${title}"></div>`).join("")}
        <div class="presets">
          <button class="preset" data-preset="day"><ha-icon icon="mdi:white-balance-sunny"></ha-icon>${this.t("day")}</button>
          <button class="preset" data-preset="evening"><ha-icon icon="mdi:weather-sunset"></ha-icon>${this.t("evening")}</button>
          <button class="preset" data-preset="night"><ha-icon icon="mdi:weather-night"></ha-icon>${this.t("night")}</button>
        </div>
        <div class="status" role="status"></div>
      </ha-card>`;
    this.editing=new Set();
    for(const key of ["brightness","warm","temperature"]){
      const input=this.$(key);
      input.addEventListener("pointerdown",()=>this.editing.add(key));
      input.addEventListener("pointercancel",()=>{this.editing.delete(key);this.sync();});
      input.addEventListener("input",()=>{this.editing.add(key);this.showValue(key);this.updatePreview();});
      input.addEventListener("change",async()=>{
        const value=Number(input.value);
        await this.command("number","set_value",{entity_id:this.config[key],value});
        this.editing.delete(key);this.sync();
      });
      input.addEventListener("blur",()=>{this.editing.delete(key);this.sync();});
    }
    this.$("power").addEventListener("click",()=>this.command("switch","toggle",{entity_id:this.config.power}));
    const presets={day:{bright:100,red:0,temp:6500},evening:{bright:60,red:15,temp:3000},night:{bright:25,red:35,temp:1800}};
    this.shadowRoot.querySelectorAll("[data-preset]").forEach(button=>button.addEventListener("click",async()=>{
      await this.command("midnightbeam","apply_preset",{entry_id:this.config.entry_id,preset:button.dataset.preset});
    }));
  }
  $(id){return this.shadowRoot.getElementById(id);}
  showValue(key){const input=this.$(key);this.$(key+"-value").textContent=input.value+(key==="temperature"?" K":"%");}
  available(state){return state && !["unknown","unavailable"].includes(state.state);}
  sync(){
    for(const key of ["brightness","warm","temperature"]){
      const state=this._hass?.states[this.config[key]],input=this.$(key);
      const ok=this.available(state)&&Number.isFinite(Number(state.state));
      input.disabled=!ok;
      if(ok&&!this.editing.has(key)){input.value=Number(state.state);this.showValue(key);}
      if(!ok)this.$(key+"-value").textContent="—";
    }
    const power=this._hass?.states[this.config.power],on=power?.state==="on",ok=this.available(power);
    this.$("power").disabled=!ok;this.$("power").classList.toggle("active",on);this.$("power").setAttribute("aria-pressed",String(on));
    this.shadowRoot.querySelectorAll("[data-preset]").forEach(b=>b.disabled=!ok);
    this.updatePreview();
  }
  updatePreview(){
    const on=this.$("power").classList.contains("active");
    const brightness=Number(this.$("brightness").value);
    const warm=Number(this.$("warm").value);
    const temp=Number(this.$("temperature").value);
    const cool=Math.max(0,Math.min(1,(temp-1000)/5500));
    this.shadowRoot.querySelector(".dim").style.opacity=on?String(1-brightness/100):"0";
    const tint=this.shadowRoot.querySelector(".filter");
    tint.style.background=`rgb(255,${Math.round(45+155*cool)},${Math.round(8+160*cool)})`;
    tint.style.opacity=on?String(warm/100*.65):"0";
  }
  async command(domain,service,data){
    const status=this.shadowRoot.querySelector(".status");
    try{await this._hass.callService(domain,service,data);status.textContent="";}
    catch(err){status.textContent=this.t("error")+(err.message||err);}
  }
}
if(!customElements.get("midnightbeam-card")) customElements.define("midnightbeam-card",MidnightBeamCard);

class MidnightBeamCardEditor extends HTMLElement {
  setConfig(config){ this._config={...config}; this.render(); }
  set hass(hass){ this._hass=hass; if(!this._loaded) this.load(); }
  disconnectedCallback(){ this.stopScan(); }
  stopScan(){
    this._scanning=false;
    if(this._stream){ this._stream.getTracks().forEach(track=>track.stop()); this._stream=null; }
    if(this._video) this._video.srcObject=null;
  }
  async scan(){
    if(!this._hass?.user?.is_admin){this._message.textContent="Only a Home Assistant administrator can add a device.";return;}
    if(!window.isSecureContext || !navigator.mediaDevices?.getUserMedia || !("BarcodeDetector" in window)){
      this._message.textContent="Camera scanning is unavailable here. Scan with your phone camera and paste the link in the MidnightBeam integration setup.";return;
    }
    this.stopScan();
    try {
      const detector=new BarcodeDetector({formats:["qr_code"]});
      this._stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:"environment"}},audio:false});
      if(!this.isConnected){this.stopScan();return;}
      this._video.srcObject=this._stream; this._video.hidden=false; this._scanning=true;
      await this._video.play();
      this._message.textContent="Point the camera at the MidnightBeam QR code.";
      while(this._scanning){
        const codes=await detector.detect(this._video);
        if(codes.length){
          const link=codes[0].rawValue;
          this.stopScan(); this._video.hidden=true;
          await this.addFromLink(link); return;
        }
        await new Promise(resolve=>setTimeout(resolve,250));
      }
    } catch(e){
      this.stopScan(); if(this._video) this._video.hidden=true;
      this._message.textContent="Camera could not scan. Check camera permission or use the scanned-link option in integration setup.";
    }
  }
  async addFromLink(link){
    this._message.textContent="Pairing device...";
    let flow;
    try {
      flow=await this._hass.callApi("POST","config/config_entries/flow",{handler:"midnightbeam"});
      if(flow.type!=="menu") throw new Error("Unexpected setup step");
      const path=`config/config_entries/flow/${encodeURIComponent(flow.flow_id)}`;
      const form=await this._hass.callApi("POST",path,{next_step_id:"qr_link"});
      if(form.type!=="form" || form.step_id!=="qr_link") throw new Error("Unexpected pairing form");
      const result=await this._hass.callApi("POST",path,{name:"MidnightBeam",pairing_link:link});
      if(result.type!=="create_entry") throw new Error("Pairing failed");
      flow=null;
      this._loaded=false; await this.load();
      this._message.textContent="Device added. Select it above after it appears.";
    } catch(e){
      this._message.textContent="Pairing failed. Check the QR code, TV connection, and administrator permissions.";
    } finally {
      if(flow?.flow_id){try{await this._hass.callApi("DELETE",`config/config_entries/flow/${encodeURIComponent(flow.flow_id)}`);}catch(e){}}
    }
  }
  async load(){
    this._loaded=true;
    try { this._devices=(await this._hass.callWS({type:"config/device_registry/list"})).filter(d=>d.identifiers.some(i=>i[0]==="midnightbeam")); this.render(); }
    catch(e){ this._loaded=false; }
  }
  render(){
    if(!this._config) return;
    this.stopScan();
    this.replaceChildren();
    const label=document.createElement("label"); label.textContent="MidnightBeam device";
    const select=document.createElement("select"); select.style.cssText="display:block;width:100%;padding:12px;margin:8px 0";
    const blank=document.createElement("option"); blank.value=""; blank.textContent="Select a device"; select.append(blank);
    for(const device of this._devices||[]){ const option=document.createElement("option"); option.value=device.id; option.textContent=device.name_by_user||device.name||"MidnightBeam"; select.append(option); }
    select.value=this._config.device_id||"";
    select.addEventListener("change",()=>{this._config={...this._config,device_id:select.value}; this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this._config},bubbles:true,composed:true}));});
    label.append(select); this.append(label);
    const scan=document.createElement("button"); scan.type="button"; scan.textContent="Scan QR and add TV";
    scan.style.cssText="padding:10px;margin:8px 0"; scan.addEventListener("click",()=>this.scan()); this.append(scan);
    const cancel=document.createElement("button"); cancel.type="button"; cancel.textContent="Stop camera";
    cancel.style.cssText="padding:10px;margin:8px"; cancel.addEventListener("click",()=>{this.stopScan();this._video.hidden=true;}); this.append(cancel);
    this._video=document.createElement("video"); this._video.hidden=true; this._video.playsInline=true; this._video.muted=true; this._video.style.cssText="display:block;max-width:100%"; this.append(this._video);
    this._message=document.createElement("div"); this._message.setAttribute("role","status"); this.append(this._message);
  }
}
if(!customElements.get("midnightbeam-card-editor")) customElements.define("midnightbeam-card-editor",MidnightBeamCardEditor);
window.customCards=window.customCards||[];
if(!window.customCards.some(c=>c.type==="midnightbeam-card")) window.customCards.push({type:"midnightbeam-card",name:"MidnightBeam",description:"Control a MidnightBeam TV filter"});
