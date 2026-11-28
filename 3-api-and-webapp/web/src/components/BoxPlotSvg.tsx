"use client";

import { formatNum } from "@/utils/format";

interface BoxPlotSvgProps {
  costs: number[];
  lpCost: number | null;
  meanCost: number;
  usePersianDigits: boolean;
}

function quantile(sorted: number[], q: number): number {
  if (sorted.length === 0) return 0;
  if (sorted.length === 1) return sorted[0];
  const pos = (sorted.length - 1) * q;
  const base = Math.floor(pos);
  const rest = pos - base;
  const next = sorted[base + 1] ?? sorted[base];
  return sorted[base] + rest * (next - sorted[base]);
}

export function BoxPlotSvg({ costs, lpCost, meanCost, usePersianDigits }: BoxPlotSvgProps) {
  if (costs.length === 0) return null;

  const sorted = [...costs].sort((a, b) => a - b);
  const minVal = sorted[0];
  const maxVal = sorted[sorted.length - 1];
  const q1 = quantile(sorted, 0.25);
  const median = quantile(sorted, 0.5);
  const q3 = quantile(sorted, 0.75);

  const allVals = lpCost !== null ? [...sorted, lpCost] : sorted;
  const rawMin = Math.min(...allVals);
  const rawMax = Math.max(...allVals);
  const pad = Math.max(0.25, (rawMax - rawMin) * 0.18);
  const yMin = rawMin - pad;
  const yMax = rawMax + pad;

  const width = 500;
  const height = 260;
  const margin = { top: 24, right: 24, bottom: 38, left: 68 };
  const plotH = height - margin.top - margin.bottom;

  const toY = (v: number) => {
    const ratio = (v - yMin) / (yMax - yMin || 1);
    return margin.top + plotH * (1 - ratio);
  };

  const centerX = margin.left + (width - margin.left - margin.right) * 0.4;
  const boxW = 92;

  const ticks = 5;
  const tickValues = Array.from({ length: ticks }, (_, idx) => yMin + ((yMax - yMin) * idx) / (ticks - 1));

  return (
    <div dir="ltr" className="w-full overflow-x-auto">
      <svg viewBox={`0 0 ${width} ${height}`} className="mx-auto h-64 w-full">
        <defs>
          <linearGradient id="boxGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#FFE066" stopOpacity="0.95" />
            <stop offset="100%" stopColor="#FFD43B" stopOpacity="0.82" />
          </linearGradient>
        </defs>

        {tickValues.map((val, idx) => {
          const y = toY(val);
          return (
            <g key={idx}>
              <line
                x1={margin.left}
                x2={width - margin.right}
                y1={y}
                y2={y}
                stroke="#E2E8F0"
                strokeDasharray="3 3"
              />
              <text
                x={margin.left - 10}
                y={y + 4}
                textAnchor="end"
                fontSize="11"
                fill="#64748B"
                fontWeight="700"
              >
                {formatNum(val, 2, usePersianDigits)}
              </text>
            </g>
          );
        })}

        <line
          x1={margin.left}
          x2={margin.left}
          y1={margin.top}
          y2={height - margin.bottom}
          stroke="#CBD5E1"
          strokeWidth="1.5"
        />

        {/* LP Reference */}
        {lpCost !== null && (
          <g>
            <line
              x1={margin.left}
              x2={width - margin.right}
              y1={toY(lpCost)}
              y2={toY(lpCost)}
              stroke="#E8590C"
              strokeWidth="2.2"
              strokeDasharray="7 4"
            />
            <rect
              x={width - margin.right - 98}
              y={toY(lpCost) - 21}
              width="94"
              height="18"
              rx="6"
              fill="#FFF4E6"
              stroke="#F76707"
              strokeWidth="1"
            />
            <text
              x={width - margin.right - 51}
              y={toY(lpCost) - 8}
              textAnchor="middle"
              fontSize="10.5"
              fontWeight="800"
              fill="#D9480F"
            >
              LP = {formatNum(lpCost, 2, usePersianDigits)}
            </text>
          </g>
        )}

        {/* Whiskers */}
        <line x1={centerX} x2={centerX} y1={toY(maxVal)} y2={toY(q3)} stroke="#4B2A8F" strokeWidth="2.2" />
        <line x1={centerX} x2={centerX} y1={toY(q1)} y2={toY(minVal)} stroke="#4B2A8F" strokeWidth="2.2" />
        <line x1={centerX - 24} x2={centerX + 24} y1={toY(maxVal)} y2={toY(maxVal)} stroke="#4B2A8F" strokeWidth="2.2" />
        <line x1={centerX - 24} x2={centerX + 24} y1={toY(minVal)} y2={toY(minVal)} stroke="#4B2A8F" strokeWidth="2.2" />

        {/* Box */}
        <rect
          x={centerX - boxW / 2}
          y={toY(q3)}
          width={boxW}
          height={Math.max(4, toY(q1) - toY(q3))}
          rx={8}
          fill="url(#boxGrad)"
          stroke="#4B2A8F"
          strokeWidth="2.2"
        />

        {/* Median */}
        <line
          x1={centerX - boxW / 2}
          x2={centerX + boxW / 2}
          y1={toY(median)}
          y2={toY(median)}
          stroke="#311766"
          strokeWidth="3.2"
        />

        {/* Individual Run Points */}
        {costs.map((c, idx) => {
          const offset = ((idx % 7) - 3) * 7.5;
          return (
            <circle
              key={idx}
              cx={centerX + offset}
              cy={toY(c)}
              r={3.2}
              fill="#7B4FD6"
              fillOpacity="0.65"
              stroke="#FFFFFF"
              strokeWidth="0.6"
            />
          );
        })}

        {/* Mean Diamond */}
        <polygon
          points={`${centerX},${toY(meanCost) - 6} ${centerX + 6},${toY(meanCost)} ${centerX},${toY(meanCost) + 6} ${centerX - 6},${toY(meanCost)}`}
          fill="#059669"
          stroke="#FFFFFF"
          strokeWidth="1.5"
        />

        {/* Summary Card inside SVG */}
        <g transform={`translate(${centerX + boxW / 2 + 24}, ${margin.top + 8})`}>
          <rect x="0" y="0" width="148" height="106" rx="10" fill="#F8F5FF" stroke="#DDD2FA" strokeWidth="1.2" />
          <text x="12" y="22" fontSize="11" fill="#4B2A8F" fontWeight="800">
            Max: {formatNum(maxVal, 2, usePersianDigits)}
          </text>
          <text x="12" y="40" fontSize="11" fill="#4B2A8F" fontWeight="700">
            Q3: {formatNum(q3, 2, usePersianDigits)}
          </text>
          <text x="12" y="58" fontSize="11" fill="#311766" fontWeight="800">
            Median: {formatNum(median, 2, usePersianDigits)}
          </text>
          <text x="12" y="76" fontSize="11" fill="#059669" fontWeight="800">
            ◆ Mean: {formatNum(meanCost, 2, usePersianDigits)}
          </text>
          <text x="12" y="94" fontSize="11" fill="#4B2A8F" fontWeight="700">
            Q1: {formatNum(q1, 2, usePersianDigits)} | Min: {formatNum(minVal, 2, usePersianDigits)}
          </text>
        </g>

        <text x={centerX} y={height - 10} textAnchor="middle" fontSize="12" fontWeight="700" fill="#334155">
          توزیع هزینه در {formatNum(costs.length, 0, usePersianDigits)} اجرای مستقل
        </text>
      </svg>
    </div>
  );
}
