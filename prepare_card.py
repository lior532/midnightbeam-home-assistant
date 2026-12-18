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
src += '''
class MidnightBeamCardEditor extends HTMLElement {
  setConfig(config){ this._config={...config}; this.render(); }
  set hass(hass){ this._hass=hass; if(!this._loaded) this.load(); }
  async load(){
    this._loaded=true;
    try { this._devices=(await this._hass.callWS({type:"config/device_registry/list"})).filter(d=>d.identifiers.some(i=>i[0]==="midnightbeam")); this.render(); }
    catch(e){ this._loaded=false; }
  }
  render(){
    if(!this._config) return;
    this.replaceChildren();
    const label=document.createElement("label"); label.textContent="MidnightBeam device";
    const select=document.createElement("select"); select.style.cssText="display:block;width:100%;padding:12px;margin:8px 0";
    const blank=document.createElement("option"); blank.value=""; blank.textContent="Select a device"; select.append(blank);
    for(const device of this._devices||[]){ const option=document.createElement("option"); option.value=device.id; option.textContent=device.name_by_user||device.name||"MidnightBeam"; select.append(option); }
    select.value=this._config.device_id||"";
    select.addEventListener("change",()=>{this._config={...this._config,device_id:select.value}; this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:this._config},bubbles:true,composed:true}));});
    label.append(select); this.append(label);
  }
}
if(!customElements.get("midnightbeam-card-editor")) customElements.define("midnightbeam-card-editor",MidnightBeamCardEditor);
window.customCards=window.customCards||[];
if(!window.customCards.some(c=>c.type==="midnightbeam-card")) window.customCards.push({type:"midnightbeam-card",name:"MidnightBeam",description:"Control a MidnightBeam TV filter"});
'''
target = Path('custom_components/midnightbeam/frontend/midnightbeam-card.js')
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(src,encoding='utf-8')
