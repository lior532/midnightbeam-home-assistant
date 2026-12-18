"""Build the integration card from the preserved proof of concept."""
from pathlib import Path

src = Path('reference/midnightbeam-card.js').read_text(encoding='utf-8')
src = src.replace('  setConfig(config) {', '''  static getConfigElement() { return document.createElement("midnightbeam-card-editor"); }
  static getStubConfig() { return {}; }
  setConfig(config) {''')
start = src.index('    this.config = {')
end = src.index('    if (!this.shadowRoot)', start)
src = src[:start] + '''    this.config = {...config};
    this._resolvedDevice = null;
''' + src[end:]
src = src.replace('set hass(hass){ this._hass=hass; if(this.shadowRoot && this.config) this.sync(); }', '''set hass(hass){ this._hass=hass; if(this.shadowRoot && this.config) { this.resolveDevice(); this.sync(); } }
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
  }''')
src = src.replace('await this.command("rest_command","midnightbeam_set",{payload:{on:true,...presets[button.dataset.preset]}});\n      await this.command("homeassistant","update_entity",{entity_id:this.config.sensor});', 'await this.command("midnightbeam","apply_preset",{entry_id:this.config.entry_id,preset:button.dataset.preset});')
src = src.replace('  render(){\n    const rows = [', '''  t(key){
    const text={
      en:{title:"TV Brightness",brightness:"Screen brightness",warm:"Warm filter",temperature:"Color temperature",caption:"Illustration of the filter effect",power:"Toggle filter",day:"Day",evening:"Evening",night:"Night",error:"Error sending command: "},
      he:{title:"בהירות הטלוויזיה",brightness:"בהירות המסך",warm:"גוון חם",temperature:"טמפרטורת צבע",caption:"המחשה של השפעת הפילטר",power:"הפעלת פילטר",day:"יום",evening:"ערב",night:"לילה",error:"שגיאה בשליחת הפקודה: "}
    };
    return text[this._locale || "en"][key];
  }
  render(){
    const rows = [''')
src = src.replace('set hass(hass){ this._hass=hass; if(this.shadowRoot && this.config) { this.resolveDevice(); this.sync(); } }', '''set hass(hass){
    const locale=(hass.language||"en").toLowerCase().startsWith("he")?"he":"en";
    const changed=this._locale!==locale; this._locale=locale; this._hass=hass;
    if(this.shadowRoot && this.config) { if(changed)this.render(); this.resolveDevice(); this.sync(); }
  }''')
for old, new in (
    ('"בהירות המסך"', 'this.t("brightness")'),
    ('"גוון חם"', 'this.t("warm")'),
    ('"טמפרטורת צבע"', 'this.t("temperature")'),
    ('<ha-card dir="rtl">', '<ha-card dir="${this._locale === "he" ? "rtl" : "ltr"}">'),
    ('</ha-icon>בהירות הטלוויזיה</div>', '</ha-icon>${this.t("title")}</div>'),
    ('aria-label="הפעלת פילטר"', 'aria-label="${this.t("power")}"'),
    ('>המחשה של השפעת הפילטר</div>', '>${this.t("caption")}</div>'),
    ('>יום</button>', '>${this.t("day")}</button>'),
    ('>ערב</button>', '>${this.t("evening")}</button>'),
    ('>לילה</button>', '>${this.t("night")}</button>'),
    ('"שגיאה בשליחת הפקודה: "+', 'this.t("error")+'),
):
    assert old in src, old
    src = src.replace(old, new)
src = src.replace('he:{title:"בהירות הטלוויזיה",brightness:this.t("brightness"),warm:this.t("warm"),temperature:this.t("temperature")', 'he:{title:"בהירות הטלוויזיה",brightness:"בהירות המסך",warm:"גוון חם",temperature:"טמפרטורת צבע"')
src += '''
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
'''
target = Path('custom_components/midnightbeam/frontend/midnightbeam-card.js')
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(src,encoding='utf-8')
