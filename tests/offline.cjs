// Run the exported Binjgb engine in Node with isolated, in-memory peripherals.
// This checks the embedded program, button events and SRAM, without a browser.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const crypto = require('node:crypto');
const path = require('node:path');
const base = path.join(__dirname, '..', 'build');
const html = fs.readFileSync(process.argv[2] || path.join(base, 'RetroMoto.html'), 'utf8');
const blocks = [...html.matchAll(/<script>([\s\S]*?)<\/script>/gi)].map(m => m[1]);
assert.equal(blocks.length, 3);
const bytes = [...html.matchAll(/atob\('([A-Za-z0-9+/=]+)'\)/g)].map(m => Buffer.from(m[1], 'base64'));
assert.equal(bytes.length, 2);
for (const b of bytes) console.log(b.length, crypto.createHash('sha256').update(b).digest('hex'));
const storage = new Map();
const noop = () => {};
const event = key => ({key, preventDefault:noop});
const getContext = () => ({
  createImageData:(w,h) => ({data:new Uint8ClampedArray(w*h*4)}),
  putImageData:noop
});
const element = () => ({addEventListener:noop, removeEventListener:noop, style:{}, getContext});
class AudioContext {
  sampleRate=48000;
  currentTime=0;
  suspend(){}
  resume(){}
  createBuffer(){return {getChannelData: () => new Float32Array(4096)}}
  createBufferSource(){return {connect:noop, start:noop}}
}
async function boot(disabled=false) {
  const notice = {hidden:true};
  const listeners = {};
  const navigator = {userAgent:'iPad', getGamepads:()=>[]};
  const window = {
    navigator, location:{href:'file:///RetroMoto.html'},
    addEventListener:(type,fn)=>{(listeners[type] ??= new Set()).add(fn)},
    removeEventListener:(type,fn)=>listeners[type]?.delete(fn)
  };
  const context = vm.createContext({
    window,navigator,atob,console,AudioContext,URL,
    fetch:()=>{throw Error('Unexpected network request')},
    document:{documentElement:{},querySelector:element,createElement:element,getElementById:()=>notice},
    requestAnimationFrame:noop,cancelAnimationFrame:noop,setInterval:noop,clearInterval:noop,
    localStorage:{
      getItem(k){if(disabled)throw Error('disabled'); return storage.get(k) ?? null},
      setItem(k,v){if(disabled)throw Error('disabled');storage.set(k,v)}
    }
  });
  for(const b of blocks) vm.runInContext(b,context);
  await vm.runInContext('binjgbPromise',context);
  await new Promise(resolve=>setImmediate(resolve));
  const game=vm.runInContext('emulator',context);
  assert(game);
  assert.equal(notice.hidden,!disabled);
  function step(n) {game.runUntil(game.ticks+n*70224);game.video.renderTexture()}
  function send(type,key) { for(const fn of listeners[type] || []) fn(event(key)); }
  function tap(key) {send('keydown',key); step(6);send('keyup',key);step(25)}
  // Check the completed Canvas2D frame. The live PPU buffer can be mid-scanline.
  function picture(name) {
    const pixels=Buffer.from(game.video.renderer.imageData.data);
    assert.equal(pixels.length,160*144*4);
    const colors=new Set(new Uint32Array(pixels.buffer,pixels.byteOffset,160*144));
    assert(colors.size>=5, name+' is blank');
    return pixels;
  }
  step(180);
  const title = picture('title');
  if (!disabled && !storage.size) {
    // The actual browser emulator should never flash or spray dirt on the title.
    const poses = new Set();
    for (let frame=0; frame<128; ++frame) {
      step(1);
      const pixels = Buffer.from(game.video.renderer.imageData.data);
      poses.add(crypto.createHash('sha256').update(pixels).digest('hex'));
      for (let i=0; i<pixels.length; ++i) {
        if (pixels[i]===title[i]) continue;
        const x=(i>>2)%160, y=Math.floor((i>>2)/160);
        assert((x-46)**2+(y-110)**2<=100 || (x-121)**2+(y-87)**2<=144,
               'Unexpected title animation at '+x+','+y+' on frame '+frame);
      }
    }
    assert.equal(poses.size,4);
    console.log('Binjgb title change confined to the spokes over 128 frames.');
  }
  tap('Enter');
  return {game,step,send,tap,picture};
}
(async()=>{
  const a=await boot();
  const main=a.picture('menu');
  a.tap('Shift');
  assert(a.picture('Select on menu').equals(main));
  a.tap('ArrowUp');a.tap('z');
  const initial=a.picture('guide with music');
  a.tap('Shift');
  assert(a.picture('Select in guide').equals(initial));
  a.tap('ArrowDown');a.tap('ArrowLeft');a.tap('x');
  assert(a.picture('canceled mute').equals(initial));
  a.tap('ArrowDown');a.tap('ArrowRight');a.tap('z');
  const help=a.picture('guide with effects only');
  assert(!initial.equals(help));
  a.send('pagehide');
  assert.equal(JSON.parse(storage.get('motoretro.sram.v1')).length,32768);
  const b=await boot();
  assert(b.picture('restored').equals(main));
  b.tap('ArrowUp');b.tap('z');
  assert(b.picture('restored audio').equals(help));
  b.tap('x');b.tap('ArrowDown');
  b.tap('z');b.tap('z');b.tap('z');b.step(12);
  const grid=b.picture('grid');
  b.send('keydown','z'); b.step(216);
  const jump=b.picture('race');
  assert(!jump.equals(grid));
  b.send('keydown','x');b.step(10);b.tap('ArrowDown');b.step(220);
  b.send('blur');
  const hot=b.picture('turbo');
  assert(!hot.equals(jump));
  b.step(2700);
  const finish=b.picture('coasting');
  assert(!finish.equals(hot));
  const c=await boot(true);
  assert(c.picture('memory only').equals(main));
  c.tap('ArrowUp');c.tap('z');c.tap('ArrowDown');c.tap('ArrowRight');c.tap('z');
  assert(c.picture('effects only in memory').equals(help));
  c.send('pagehide');
  console.log('Binjgb boot, keyboard, grid, racing, turbo, storage round trip and restricted storage passed.');
})().catch(err=>{console.error(String(err),err.stack?.split('\n').filter(s=>s.length<220).slice(-8));process.exitCode=1});
