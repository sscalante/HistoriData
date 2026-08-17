import { useEffect, useRef } from 'react';

export default function NetworkGraph({ data, width = 600, height = 400 }) {
  const svgRef = useRef(null);

  useEffect(() => {
    if (!data?.nodos?.length || !svgRef.current) return;
    drawGraph();
  }, [data]);

  const drawGraph = () => {
    const svg = svgRef.current;
    svg.innerHTML = '';
    if (!data?.nodos?.length) return;

    const cx = width / 2;
    const cy = height / 2;
    const radius = Math.min(width, height) / 2 - 60;

    const nodeMap = {};
    const positions = {};
    data.nodos.forEach((n, i) => {
      nodeMap[n.id] = n;
      const angle = (2 * Math.PI * i) / data.nodos.length;
      positions[n.id] = {
        x: cx + radius * Math.cos(angle),
        y: cy + radius * Math.sin(angle),
      };
    });

    const ns = 'http://www.w3.org/2000/svg';
    const maxWeight = Math.max(...(data.enlaces || []).map(e => e.weight), 1);

    (data.enlaces || []).forEach(e => {
      const s = positions[e.source];
      const t = positions[e.target];
      if (!s || !t) return;
      const line = document.createElementNS(ns, 'line');
      line.setAttribute('x1', s.x);
      line.setAttribute('y1', s.y);
      line.setAttribute('x2', t.x);
      line.setAttribute('y2', t.y);
      line.setAttribute('stroke', '#94a3b8');
      line.setAttribute('stroke-width', Math.max(1, (e.weight / maxWeight) * 4));
      line.setAttribute('stroke-opacity', '0.6');
      svg.appendChild(line);
    });

    data.nodos.forEach(n => {
      const pos = positions[n.id];
      const g = document.createElementNS(ns, 'g');

      const circle = document.createElementNS(ns, 'circle');
      circle.setAttribute('cx', pos.x);
      circle.setAttribute('cy', pos.y);
      circle.setAttribute('r', 8);
      circle.setAttribute('fill', '#f59e0b');
      circle.setAttribute('stroke', '#ffffff');
      circle.setAttribute('stroke-width', '2');
      g.appendChild(circle);

      const text = document.createElementNS(ns, 'text');
      text.setAttribute('x', pos.x);
      text.setAttribute('y', pos.y + 20);
      text.setAttribute('text-anchor', 'middle');
      text.setAttribute('fill', '#475569');
      text.setAttribute('font-size', '10');
      text.setAttribute('font-family', 'system-ui');
      text.textContent = n.name?.length > 20 ? n.name.slice(0, 18) + '...' : n.name;
      g.appendChild(text);

      svg.appendChild(g);
    });
  };

  if (!data?.nodos?.length) {
    return <p className="text-slate-400 text-sm text-center py-8">Sin datos de co-ocurrencia</p>;
  }

  return (
    <svg ref={svgRef} width={width} height={height} className="w-full" viewBox={`0 0 ${width} ${height}`} />
  );
}
