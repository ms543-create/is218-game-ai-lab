const canvas = document.querySelector('#court');
const ctx = canvas.getContext('2d');
const label = document.querySelector('#beat-label');
const saved = JSON.parse(document.querySelector('#replay-data').textContent);
const gridStart = 60;
const gridStep = 120;
const catchPoint = [300, 300];
const passer = [540, 540];
let timer;

function line(points) {
  ctx.beginPath();
  ctx.moveTo(...points[0]);
  for (const point of points.slice(1)) ctx.lineTo(...point);
  ctx.stroke();
}

function arc(x, y, radius, start = 0, end = Math.PI * 2) {
  ctx.beginPath();
  ctx.arc(x, y, radius, start, end);
  ctx.stroke();
}

function drawCourt() {
  ctx.fillStyle = '#142331';
  ctx.fillRect(0, 0, 600, 600);
  ctx.save();
  ctx.beginPath();
  ctx.rect(22, 24, 556, 552);
  ctx.clip();

  const planks = ['#da9b61', '#e1a970', '#dea267', '#e8b27b', '#d79a60'];
  for (let row = 0; row < 24; row++) {
    const y = 24 + row * 24;
    ctx.fillStyle = planks[row % planks.length];
    ctx.fillRect(22, y, 556, 24);
    ctx.strokeStyle = '#70462626';
    ctx.lineWidth = 1;
    line([[22, y], [578, y]]);
    for (let x = 78 + (row % 3) * 49; x < 578; x += 145) {
      line([[x, y], [x, y + 24]]);
    }
  }

  ctx.fillStyle = '#18334a';
  ctx.fillRect(237, 38, 126, 181);
  ctx.strokeStyle = '#fff1d7';
  ctx.lineWidth = 3;
  ctx.strokeRect(36, 38, 528, 524);
  ctx.strokeRect(237, 38, 126, 181);
  arc(300, 219, 63, 0, Math.PI);
  ctx.setLineDash([7, 6]);
  arc(300, 219, 63, Math.PI, Math.PI * 2);
  ctx.setLineDash([]);
  line([[98, 38], [98, 101]]);
  arc(300, 101, 202, 0, Math.PI);
  line([[502, 38], [502, 101]]);
  arc(300, 562, 59, Math.PI, Math.PI * 2);

  // The dotted lines show the puzzle grid separately from the court markings.
  ctx.strokeStyle = '#192b4266';
  ctx.lineWidth = 1;
  ctx.setLineDash([3, 6]);
  for (let index = 0; index < 5; index++) {
    const coordinate = gridStart + index * gridStep;
    line([[coordinate, 60], [coordinate, 540]]);
    line([[60, coordinate], [540, coordinate]]);
  }
  ctx.setLineDash([]);
  ctx.restore();

  ctx.strokeStyle = '#ffffff';
  ctx.lineWidth = 5;
  line([[270, 70], [330, 70]]);
  ctx.strokeStyle = '#ff792f';
  ctx.lineWidth = 4;
  arc(300, 88, 15);
}

function drawCatchZone(occupied) {
  ctx.fillStyle = occupied ? '#ffe36b' : '#ffd44cd9';
  ctx.fillRect(271, 271, 58, 58);
  ctx.strokeStyle = occupied ? '#fff7be' : '#80531c';
  ctx.lineWidth = occupied ? 5 : 2;
  ctx.strokeRect(271, 271, 58, 58);
  ctx.fillStyle = '#392610';
  ctx.font = '800 12px system-ui';
  ctx.textAlign = 'center';
  ctx.fillText('CATCH', 300, 339);
}

function drawPlayer([x, y], name, number, color) {
  ctx.beginPath();
  ctx.arc(x, y, 22, 0, Math.PI * 2);
  ctx.fillStyle = '#152332';
  ctx.fill();
  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(x - 8, y - 13);
  ctx.lineTo(x - 15, y - 7);
  ctx.lineTo(x - 11, y - 1);
  ctx.lineTo(x - 8, y - 3);
  ctx.lineTo(x - 8, y + 12);
  ctx.lineTo(x + 8, y + 12);
  ctx.lineTo(x + 8, y - 3);
  ctx.lineTo(x + 11, y - 1);
  ctx.lineTo(x + 15, y - 7);
  ctx.lineTo(x + 8, y - 13);
  ctx.quadraticCurveTo(x, y - 6, x - 8, y - 13);
  ctx.fill();
  ctx.fillStyle = '#172131';
  ctx.font = '800 11px system-ui';
  ctx.textAlign = 'center';
  ctx.fillText(number, x, y + 6);

  ctx.font = '800 13px system-ui';
  const width = ctx.measureText(name).width + 16;
  ctx.fillStyle = '#152332';
  ctx.fillRect(x - width / 2, y - 44, width, 20);
  ctx.fillStyle = '#fff7ea';
  ctx.fillText(name, x, y - 30);
}

function drawBall(x, y) {
  ctx.beginPath();
  ctx.arc(x, y, 10, 0, Math.PI * 2);
  ctx.fillStyle = '#f69035';
  ctx.fill();
  ctx.strokeStyle = '#422818';
  ctx.lineWidth = 1.5;
  ctx.stroke();
  line([[x - 10, y], [x + 10, y]]);
  line([[x, y - 10], [x, y + 10]]);
  ctx.beginPath();
  ctx.moveTo(x - 7, y - 7);
  ctx.quadraticCurveTo(x + 1, y, x - 7, y + 7);
  ctx.moveTo(x + 7, y - 7);
  ctx.quadraticCurveTo(x - 1, y, x + 7, y + 7);
  ctx.stroke();
}

function draw(position, beat, passBeat = 0) {
  const ghost = position.map(coordinate => gridStart + coordinate * gridStep);
  const blocked = beat % 2 === 0;
  const defender = blocked ? [420, 420] : [540, 420];
  const atCatch = ghost.every((coordinate, index) => coordinate === catchPoint[index]);
  const passing = passBeat > 0 && beat === passBeat;
  const target = blocked ? defender : catchPoint;

  drawCourt();
  drawCatchZone(atCatch);
  if (passing) {
    ctx.strokeStyle = blocked ? '#ff7362' : '#fff4da';
    ctx.lineWidth = 4;
    ctx.setLineDash([8, 6]);
    line([passer, target]);
    ctx.setLineDash([]);
  }
  drawPlayer(passer, 'YOU', '05', '#f8c366');
  drawPlayer(defender, 'DEFENDER', '12', '#ff958c');
  drawPlayer(ghost, 'GHOST', '00', '#8de3ed');
  if (beat === 0) drawBall(passer[0] - 27, passer[1] + 7);
  if (passing) drawBall(target[0] - 12, target[1] + 17);
}

function animate(positions, passBeat) {
  clearInterval(timer);
  let beat = 0;
  draw(positions[0], 0);
  label.textContent = 'Ghost starts at the bottom-left corner.';
  timer = setInterval(() => {
    beat++;
    const position = positions[beat];
    draw(position, beat, passBeat);
    const location = position[0] === 2 && position[1] === 2 ? ' · Ghost in the catch zone' : '';
    const pass = beat === passBeat ? ' · Pass thrown' : '';
    label.textContent = `Beat ${beat} · Lane ${beat % 2 === 0 ? 'blocked' : 'open'}${location}${pass}`;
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
      label.textContent = `Beat ${positions.length}: Moving ${select.value} takes your ghost off the court.`;
      return;
    }
    positions.push(next);
  }
  animate(positions, Number(document.querySelector('[name=pass_beat]').value));
});
