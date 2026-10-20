import { useEffect, useRef } from 'react';
import * as d3 from 'd3';

export default function NetworkGraph({ data, width = 700, height = 350 }) {
  const svgRef = useRef(null);

  useEffect(() => {
    if (!data?.nodos?.length || !svgRef.current) return;
    
    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const nodos = data.nodos;
    const enlaces = data.enlaces || [];

    if (!nodos.length) return;

    const simulation = d3.forceSimulation(nodos)
      .force('link', d3.forceLink(enlaces).id(d => d.id).distance(80).strength(0.3))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collision', d3.forceCollide().radius(d => 16 + (d.name?.length || 5) * 3).strength(0.5))
      .alphaDecay(0.02)
      .velocityDecay(0.4);

    const maxWeight = Math.max(...enlaces.map(e => e.weight), 1);

    const link = svg.append('g')
      .attr('stroke', '#94a3b8')
      .attr('stroke-opacity', 0.6)
      .selectAll('line')
      .data(enlaces)
      .join('line')
      .attr('stroke-width', d => Math.max(1, (d.weight / maxWeight) * 4));

    const node = svg.append('g')
      .selectAll('g')
      .data(nodos)
      .join('g')
      .call(drag(simulation));

    node.append('circle')
      .attr('r', d => 8 + (d.name?.length || 5) * 1.5)
      .attr('fill', '#f59e0b')
      .attr('stroke', '#ffffff')
      .attr('stroke-width', 2);

    node.append('text')
      .attr('text-anchor', 'middle')
      .attr('dy', d => 14 + (d.name?.length || 5) * 1.5)
      .attr('fill', '#475569')
      .attr('font-size', '10')
      .attr('font-family', 'system-ui')
      .text(d => d.name?.length > 22 ? d.name.slice(0, 20) + '...' : d.name);

    node.append('title')
      .text(d => `${d.name} (${d.group || 'N/A'})`);

    simulation.on('tick', () => {
      link
        .attr('x1', d => d.source.x)
        .attr('y1', d => d.source.y)
        .attr('x2', d => d.target.x)
        .attr('y2', d => d.target.y);

      node
        .attr('transform', d => `translate(${d.x},${d.y})`);
    });

    function drag(simulation) {
      function dragstarted(event, d) {
        if (!event.active) simulation.alphaTarget(0.3).restart();
        d.fx = d.x;
        d.fy = d.y;
      }

      function dragged(event, d) {
        d.fx = event.x;
        d.fy = event.y;
      }

      function dragended(event, d) {
        if (!event.active) simulation.alphaTarget(0);
        d.fx = null;
        d.fy = null;
      }

      return d3.drag()
        .on('start', dragstarted)
        .on('drag', dragged)
        .on('end', dragended);
    }

    return () => {
      simulation.stop();
    };
  }, [data, width, height]);

  if (!data?.nodos?.length) {
    return <p className="text-slate-400 text-sm text-center py-8">Sin datos de co-ocurrencia</p>;
  }

  return (
    <svg ref={svgRef} width={width} height={height} className="w-full" style={{ background: '#fafafa', borderRadius: '8px' }} />
  );
}
