import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';

interface WaveformIslandProps {
  timestampsUs: number[];
  channels: Record<string, number[]>;
}

export function WaveformIsland({ timestampsUs, channels }: WaveformIslandProps) {
  const ref = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const chart = echarts.init(el);
    const channelNames = Object.keys(channels);
    const colors = ['#9D79FF', '#61DF84', '#60A5FA', '#FFC047'];

    const series = channelNames.map((name, idx) => ({
      name,
      type: 'line',
      step: 'end',
      symbol: 'none',
      lineStyle: { width: 2, color: colors[idx % colors.length] },
      data: (channels[name] ?? []).map((v) => v + (channelNames.length - 1 - idx) * 1.6),
    }));

    chart.setOption({
      backgroundColor: 'transparent',
      tooltip: { trigger: 'axis' },
      legend: {
        data: channelNames,
        textStyle: { color: '#AEADB1', fontFamily: 'Geist Mono', fontSize: 11 },
        top: 4,
      },
      grid: { left: 48, right: 16, top: 32, bottom: 28 },
      xAxis: {
        type: 'category',
        data: timestampsUs.map((t) => `${t}us`),
        axisLabel: { color: '#7B7982', fontFamily: 'Geist Mono', fontSize: 10 },
        axisLine: { lineStyle: { color: '#2A292D' } },
      },
      yAxis: {
        type: 'value',
        show: false,
      },
      series,
    });

    const onResize = () => chart.resize();
    window.addEventListener('resize', onResize);
    return () => {
      window.removeEventListener('resize', onResize);
      chart.dispose();
    };
  }, [channels, timestampsUs]);

  return <div ref={ref} className="w-full h-64" dir="ltr" role="img" aria-label="ISR Logic Analyzer Waveform" />;
}

export default WaveformIsland;
