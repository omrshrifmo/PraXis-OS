import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';

interface QualityRadarIslandProps {
  cp: number;
  cpk: number;
  sigmaLevel: number;
  rollingYieldPct: number;
  ramMb: number;
}

export function QualityRadarIsland({
  cp,
  cpk,
  sigmaLevel,
  rollingYieldPct,
  ramMb,
}: QualityRadarIslandProps) {
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const chart = echarts.init(el);
    const ramHeadroom = Math.max(0, Math.min(100, ((64 - ramMb) / 64) * 100));

    chart.setOption({
      backgroundColor: 'transparent',
      radar: {
        indicator: [
          { name: 'Cp', max: 3.0 },
          { name: 'Cpk', max: 3.0 },
          { name: 'Sigma', max: 6.5 },
          { name: 'Yield %', max: 100 },
          { name: 'RAM Headroom', max: 100 },
        ],
        axisName: { color: '#aeadb1', fontSize: 11, fontFamily: 'Geist Mono' },
        splitArea: { areaStyle: { color: ['rgba(157,121,255,0.03)', 'rgba(157,121,255,0.06)'] } },
        splitLine: { lineStyle: { color: '#2a292d' } },
        axisLine: { lineStyle: { color: '#3d3b42' } },
      },
      series: [
        {
          type: 'radar',
          data: [
            {
              value: [cp, cpk, sigmaLevel, rollingYieldPct, Number(ramHeadroom.toFixed(1))],
              areaStyle: { color: 'rgba(157, 121, 255, 0.22)' },
              lineStyle: { color: '#9D79FF', width: 2 },
              itemStyle: { color: '#61DF84' },
            },
          ],
        },
      ],
    });

    const onResize = () => chart.resize();
    window.addEventListener('resize', onResize);
    return () => {
      window.removeEventListener('resize', onResize);
      chart.dispose();
    };
  }, [cp, cpk, ramMb, rollingYieldPct, sigmaLevel]);

  return <div ref={containerRef} className="w-full h-56" role="img" aria-label="Six Sigma Quality Radar" />;
}

export default QualityRadarIsland;
