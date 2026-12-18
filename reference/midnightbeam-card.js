/* Standalone Lovelace card. No external dependencies or pairing credentials. */
class MidnightBeamCard extends HTMLElement {
  setConfig(config) {
    this.config = {
      brightness: "number.tv_brightness",
      warm: "number.tv_warm_filter",
      temperature: "number.tv_color_temperature",
      power: "switch.tv_screen_filter",
      sensor: "sensor.midnightbeam_brightness",
      ...config
    };
    if (!this.shadowRoot) this.attachShadow({mode:"open"});
    this.render();
    if (this._hass) this.sync();
  }
  getCardSize(){ return 7; }
  set hass(hass){ this._hass=hass; if(this.shadowRoot && this.config) this.sync(); }
  render(){
    const rows = [
      ["brightness","בהירות המסך","mdi:brightness-6",5,100,1,"%"],
      ["warm","גוון חם","mdi:weather-sunset",0,100,1,"%"],
      ["temperature","טמפרטורת צבע","mdi:thermometer",1000,6500,100,"K"]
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
      <ha-card dir="rtl">
        <div class="head"><div class="heading"><ha-icon icon="mdi:television"></ha-icon>בהירות הטלוויזיה</div><button id="power" class="power" aria-label="הפעלת פילטר" aria-pressed="false"><ha-icon icon="mdi:power"></ha-icon></button></div>
        <div class="tv-wrap"><div class="tv" aria-hidden="true"><div class="sun"></div><div class="mountain"></div><div class="snow"></div><div class="field"></div><div class="filter"></div><div class="dim"></div></div><div class="stand"></div></div>
        <div class="caption">המחשה של השפעת הפילטר</div>
        ${rows.map(([key,title,icon,min,max,step,unit])=>`<div class="control"><label class="label" for="${key}"><span><ha-icon icon="${icon}"></ha-icon>${title}</span><output id="${key}-value">—</output></label><input id="${key}" type="range" min="${min}" max="${max}" step="${step}" data-unit="${unit}" aria-label="${title}"></div>`).join("")}
        <div class="presets">
          <button class="preset" data-preset="day"><ha-icon icon="mdi:white-balance-sunny"></ha-icon>יום</button>
          <button class="preset" data-preset="evening"><ha-icon icon="mdi:weather-sunset"></ha-icon>ערב</button>
          <button class="preset" data-preset="night"><ha-icon icon="mdi:weather-night"></ha-icon>לילה</button>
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
      await this.command("rest_command","midnightbeam_set",{payload:{on:true,...presets[button.dataset.preset]}});
      await this.command("homeassistant","update_entity",{entity_id:this.config.sensor});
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
    catch(err){status.textContent="שגיאה בשליחת הפקודה: "+(err.message||err);}
  }
}
if(!customElements.get("midnightbeam-card")) customElements.define("midnightbeam-card",MidnightBeamCard);
