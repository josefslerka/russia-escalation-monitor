/* This inset uses the same Natural Earth geometry and country annotations as the full map. */
(() => {
  const canvas = document.querySelector('[data-edition-map]');
  if (!canvas || !window.d3) return;
  const context = canvas.getContext('2d');
  if (!context) return;
  const {features, areas} = JSON.parse(document.getElementById('edition-atlas').textContent);
  const selected = new Set(areas);

  function draw() {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    if (!width || !height) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 3);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const projection = d3.geoConicConformal().parallels([43, 60]).rotate([-18, 0])
      .center([0, 52]).translate([width / 2, height * .55]).scale(Math.min(width * 1.45, height * 2.9))
      .clipExtent([[0, 0], [width, height]]);
    const path = d3.geoPath(projection, context);
    const measure = d3.geoPath(projection);
    context.fillStyle = '#183c34';
    context.fillRect(0, 0, width, height);
    for (const feature of features) {
      context.beginPath();
      path(feature);
      context.fillStyle = selected.has(feature.id) ? '#aebf8c' : '#375a4d';
      context.fill();
      context.lineWidth = .8;
      context.strokeStyle = '#193e33';
      context.stroke();
    }
    context.beginPath();
    path(d3.geoGraticule().step([10, 10])());
    context.lineWidth = .65;
    context.setLineDash([2, 4]);
    context.strokeStyle = 'rgba(211,231,203,.29)';
    context.stroke();
    context.setLineDash([]);

    const placed = [];
    context.textAlign = 'center';
    context.textBaseline = 'middle';
    // Country names, positioned on their visible territory. No incident locations are inferred.
    const labels = features.filter(f => f.properties.name && (selected.has(f.id) || ['POL', 'DEU', 'FRA', 'FIN', 'SWE', 'ROU'].includes(f.id)));
    labels.sort((a, b) => Number(selected.has(b.id)) - Number(selected.has(a.id)));
    for (const feature of labels) {
      const [x, y] = measure.centroid(feature);
      const active = selected.has(feature.id);
      context.font = (active ? '600 ' : '') + (width < 370 ? '10px' : '12px') + ' system-ui, sans-serif';
      const name = feature.properties.name;
      const half = context.measureText(name).width / 2 + 4;
      if (!Number.isFinite(x) || x - half < 4 || x + half > width - 4 || y < 39 || y > height - 10) continue;
      if (placed.some(box => Math.abs(box.x - x) < box.half + half && Math.abs(box.y - y) < 16)) continue;
      context.lineJoin = 'round';
      context.lineWidth = 3;
      context.strokeStyle = active ? '#aebf8c' : '#375a4d';
      context.strokeText(name, x, y);
      context.fillStyle = active ? '#18382a' : '#c3d0c0';
      context.fillText(name, x, y);
      placed.push({x, y, half});
    }
  }
  draw();
  new ResizeObserver(draw).observe(canvas);
})();
