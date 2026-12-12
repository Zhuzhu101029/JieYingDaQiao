let audioContext, master, beat = 0, muted = false;
function playSound(type) {
  if (!audioContext || muted) return;
  const ctx = audioContext;
  function note(hz, seconds, level, delay = 0, noise = false) {
    const time = ctx.currentTime + delay;
    const volume = ctx.createGain();
    volume.gain.setValueAtTime(0, time);
    volume.gain.linearRampToValueAtTime(level, time + .012);
    volume.gain.exponentialRampToValueAtTime(.0001, time + seconds);
    volume.connect(master);
    let source;
    if (noise) {
      source = ctx.createBufferSource();
      source.buffer = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * seconds), ctx.sampleRate);
      const samples = source.buffer.getChannelData(0);
      for (let i=0; i<samples.length; i++) samples[i] = Math.random()*2-1;
      const filter = ctx.createBiquadFilter();
      filter.type = 'bandpass';
      filter.frequency.value = hz;
      source.connect(filter).connect(volume);
    } else {
      source = ctx.createOscillator();
      source.frequency.value = hz;
      source.connect(volume);
    }
    source.start(time);
    source.stop(time + seconds);
  }
  switch(type) {
    case 'box': note(180,.5,.2); note(680,.3,.09,.15,true); note(93,.55,.19,.28); break;
    case 'lamp': note(3200,.4,.16,0,true); [294,440,587,740].forEach((f,i)=>note(f,3,.09,i*.25)); break;
    case 'step': note(122,.14,.08); note(330,.17,.06,0,true); break;
    case 'cut': note(1700,.23,.16,0,true); note(490,.14,.06); break;
    case 'music': {
      const pitch = [294,370,440,494,440,370,330,0,247,294,330,370,330,294,220,0][beat++%16];
      if(pitch) { note(pitch,3,.052); note(pitch*2,1,.013); note(pitch/2,3,.025); }
      break;
    }
    default: note(1900,.24,.09,0,true); note(1100,.3,.07,.07,true);
  }
}
function enableAudio() {
  if (!window.AudioContext) return;
  if (!audioContext) {
    audioContext = new AudioContext();
    master = audioContext.createGain();
    master.connect(audioContext.destination);
    playSound('music');
    setInterval(()=>{ if(!document.hidden) playSound('music'); },1550);
  }
  audioContext.resume();
}
document.querySelector('#sound').onclick = function(){
  muted = !muted;
  enableAudio();
  if(master) master.gain.value = muted ? 0 : 1;
  this.textContent = muted ? '声音 · 关' : '声音 · 开';
};
