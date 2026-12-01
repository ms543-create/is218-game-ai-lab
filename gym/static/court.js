const canvas = document.querySelector('#court');
const ctx = canvas.getContext('2d');
const label = document.querySelector('#beat-label');
const saved = JSON.parse(document.querySelector('#replay-data').textContent);
let timer;
function draw(position, beat, passBeat = 0) {
  ctx.fillStyle = '#203a48';
  ctx.fillRect(0, 0, 600, 600);
  ctx.strokeStyle = '#617c86';
  for (let i = 0; i < 5; i++) {
    ctx.beginPath(); ctx.moveTo(60 + i * 120, 60); ctx.lineTo(60 + i * 120, 540); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(60, 60 + i * 120); ctx.lineTo(540, 60 + i * 120); ctx.stroke();
  }
  ctx.fillStyle = '#e9b553'; ctx.fillRect(274, 274, 52, 52);
  ctx.strokeStyle = '#ff965b'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.arc(300, 42, 19, 0, Math.PI * 2); ctx.stroke(); ctx.lineWidth = 1;
  const marker = (x, y, color, name) => {
    ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y, 22, 0, Math.PI * 2); ctx.fill();
    ctx.font = '18px sans-serif'; ctx.textAlign = 'center'; ctx.fillStyle = '#fff'; ctx.fillText(name, x, y - 30);
  };
  marker(540, 540, '#e9b553', 'YOU');
  marker(beat % 2 === 0 ? 420 : 540, 420, '#fb9292', 'DEFENDER');
  marker(60 + position[0] * 120, 60 + position[1] * 120, '#8de3ed', 'GHOST');
  if (beat === passBeat) {
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(540, 540); ctx.lineTo(300, 300); ctx.stroke(); ctx.lineWidth = 1;
  }
}
function animate(positions, passBeat) {
  clearInterval(timer);
  let beat = 0;
  draw(positions[0], 0);
  timer = setInterval(() => {
    beat++;
    draw(positions[beat], beat, passBeat);
    label.textContent = 'Beat ' + beat + (beat === passBeat ? ' · Pass to the catch zone' : '');
    if (beat === positions.length - 1) clearInterval(timer);
  }, 650);
}
draw([0, 4], 0);
document.querySelector('#replay')?.addEventListener('click', () => animate(saved.positions, saved.pass_beat));
document.querySelector('#preview')?.addEventListener('click', () => {
  const moves = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0], wait: [0, 0] };
  const positions = [[0, 4]];
  for (const select of document.querySelectorAll('[name=step]')) {
    const last = positions[positions.length - 1];
    const move = moves[select.value];
    const next = [last[0] + move[0], last[1] + move[1]];
    if (next.some(value => value < 0 || value > 4)) {
      clearInterval(timer);
      label.textContent = 'This route leaves the court. Adjust your steps.';
      return;
    }
    positions.push(next);
  }
  animate(positions, Number(document.querySelector('[name=pass_beat]').value));
});
