import { useEffect, useRef } from 'react';
import * as echarts from 'echarts';

export interface GanttTaskItem {
  id: string;
  title: string;
  genome: string;
  start_min: number;
  end_min: number;
  worker_id: string;
  slack_min: number;
  is_critical: boolean;
}

interface GanttChartIslandProps {
  tasks: GanttTaskItem[];
}

export function GanttChartIsland({ tasks }: GanttChartIslandProps) {
  const ref = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el || tasks.length === 0) return;
    const chart = echarts.init(el);

    const labels = tasks.map((t) => t.title);
    const offsets = tasks.map((t) => t.start_min);
    const durations = tasks.map((t) => ({
      value: Math.max(1, t.end_min - t.start_min),
      itemStyle: { color: t.is_critical ? '#9D79FF' : '#61DF84', borderRadius: 3 },
    }));

    chart.setOption({
      backgroundColor: 'transparent',
      tooltip: { trigger: 'axis' },
      grid: { left: 170, right: 20, top: 16, bottom: 28 },
      xAxis: {
        type: 'value',
        name: 'min',
        axisLabel: { color: '#7B7982', fontFamily: 'Geist Mono', fontSize: 10 },
        splitLine: { lineStyle: { color: '#2A292D' } },
      },
      yAxis: {
        type: 'category',
        inverse: true,
        data: labels,
        axisLabel: { color: '#F8F7FA', fontFamily: 'Geist Mono', fontSize: 11 },
        axisLine: { lineStyle: { color: '#2A292D' } },
      },
      series: [
        {
          name: 'Start',
          type: 'bar',
          stack: 'total',
          silent: true,
          itemStyle: { borderColor: 'transparent', color: 'transparent' },
          data: offsets,
        },
        {
          name: 'Duration',
          type: 'bar',
          stack: 'total',
          data: durations,
        },
      ],
    });

    const onResize = () => chart.resize();
    window.addEventListener('resize', onResize);
    return () => {
      window.removeEventListener('resize', onResize);
      chart.dispose();
    };
  }, [tasks]);

  return <div ref={ref} className="w-full h-72" dir="ltr" role="img" aria-label="OR-Tools CP-SAT Critical Path Gantt" />;
}

export default GanttChartIsland;
