import React from "react";
import { NodeIconType } from "../types";
import { COLORS } from "../theme";

interface TechIconProps {
  type: NodeIconType;
  size?: number;
  stroke?: string;
  fill?: string;
}

export const TechIcon: React.FC<TechIconProps> = ({
  type,
  size = 56,
  stroke = COLORS.ink,
  fill = COLORS.white,
}) => {
  const sw = 2.2;
  switch (type) {
    case "client":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={10} y={12} width={44} height={30} rx={3} fill={fill} stroke={stroke} strokeWidth={sw} />
          <line x1={16} y1={21} x2={34} y2={21} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
          <line x1={16} y1={28} x2={44} y2={28} stroke={stroke} strokeWidth={2} strokeLinecap="round" opacity={0.55} />
          <path d="M5 47 H59 L54 53 H10 Z" fill={fill} stroke={stroke} strokeWidth={sw} strokeLinejoin="round" />
        </svg>
      );
    case "browser":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={8} y={10} width={48} height={44} rx={4} fill={fill} stroke={stroke} strokeWidth={sw} />
          <line x1={8} y1={21} x2={56} y2={21} stroke={stroke} strokeWidth={sw} />
          <circle cx={15} cy={15.5} r={2} fill={stroke} />
          <circle cx={22} cy={15.5} r={2} fill={stroke} />
          <circle cx={29} cy={15.5} r={2} fill={stroke} />
          <rect x={15} y={28} width={16} height={18} rx={2} stroke={stroke} strokeWidth={1.8} />
          <line x1={36} y1={31} x2={49} y2={31} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
          <line x1={36} y1={38} x2={49} y2={38} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
          <line x1={36} y1={45} x2={44} y2={45} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
        </svg>
      );
    case "switch":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={8} y={20} width={48} height={24} rx={4} fill={fill} stroke={stroke} strokeWidth={sw} />
          <path d="M18 28 H44 M40 24 L45 28 L40 32" stroke={stroke} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
          <path d="M46 36 H20 M24 32 L19 36 L24 40" stroke={stroke} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    case "router":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <circle cx={32} cy={32} r={22} fill={fill} stroke={stroke} strokeWidth={sw} />
          <path d="M32 16 V48 M16 32 H48" stroke={stroke} strokeWidth={2} strokeLinecap="round" />
          <path d="M27 21 L32 15 L37 21 M27 43 L32 49 L37 43" stroke={stroke} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
          <path d="M21 27 L15 32 L21 37 M43 27 L49 32 L43 37" stroke={stroke} strokeWidth={2} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      );
    case "cloud":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <path
            d="M18 46 H48 C53.5 46 57 42 57 37 C57 32.3 53.6 28.6 49 28.1 C47.7 20.6 41.3 15 33.5 15 C25.2 15 18.5 21.3 18 29.4 C12.4 30 8 34.4 8 39.8 C8 43.4 11.4 46 18 46 Z"
            fill={fill}
            stroke={stroke}
            strokeWidth={sw}
            strokeLinejoin="round"
          />
        </svg>
      );
    case "server":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={12} y={10} width={40} height={13} rx={3} fill={fill} stroke={stroke} strokeWidth={sw} />
          <rect x={12} y={26} width={40} height={13} rx={3} fill={fill} stroke={stroke} strokeWidth={sw} />
          <rect x={12} y={42} width={40} height={13} rx={3} fill={fill} stroke={stroke} strokeWidth={sw} />
          <circle cx={20} cy={16.5} r={2} fill={stroke} />
          <circle cx={20} cy={32.5} r={2} fill={stroke} />
          <circle cx={20} cy={48.5} r={2} fill={stroke} />
          <line x1={30} y1={16.5} x2={45} y2={16.5} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
          <line x1={30} y1={32.5} x2={45} y2={32.5} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
          <line x1={30} y1={48.5} x2={45} y2={48.5} stroke={stroke} strokeWidth={2} strokeLinecap="round" />
        </svg>
      );
    case "db":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <path d="M14 16 V48 C14 52.4 22.1 56 32 56 C41.9 56 50 52.4 50 48 V16" fill={fill} stroke={stroke} strokeWidth={sw} />
          <ellipse cx={32} cy={16} rx={18} ry={7} fill={fill} stroke={stroke} strokeWidth={sw} />
          <path d="M14 27 C14 31.4 22.1 35 32 35 C41.9 35 50 31.4 50 27" stroke={stroke} strokeWidth={sw} />
          <path d="M14 38 C14 42.4 22.1 46 32 46 C41.9 46 50 42.4 50 38" stroke={stroke} strokeWidth={sw} />
        </svg>
      );
    case "cache":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={10} y={14} width={44} height={36} rx={5} fill={fill} stroke={stroke} strokeWidth={sw} />
          <path d="M35 20 L23 34 H32 L29 44 L41 30 H32 L35 20 Z" fill={stroke} />
        </svg>
      );
    case "lb":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={10} y={14} width={16} height={36} rx={3} fill={fill} stroke={stroke} strokeWidth={sw} />
          <rect x={40} y={10} width={14} height={12} rx={2} fill={fill} stroke={stroke} strokeWidth={sw} />
          <rect x={40} y={26} width={14} height={12} rx={2} fill={fill} stroke={stroke} strokeWidth={sw} />
          <rect x={40} y={42} width={14} height={12} rx={2} fill={fill} stroke={stroke} strokeWidth={sw} />
          <path d="M26 32 L40 16 M26 32 H40 M26 32 L40 48" stroke={stroke} strokeWidth={2} />
        </svg>
      );
    case "cdn":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <circle cx={32} cy={32} r={21} fill={fill} stroke={stroke} strokeWidth={sw} />
          <ellipse cx={32} cy={32} rx={9} ry={21} stroke={stroke} strokeWidth={1.8} />
          <line x1={11} y1={32} x2={53} y2={32} stroke={stroke} strokeWidth={1.8} />
          <path d="M15 21 H49 M15 43 H49" stroke={stroke} strokeWidth={1.6} />
          <circle cx={32} cy={32} r={4} fill={stroke} />
        </svg>
      );
    case "disk":
      return (
        <svg width={size} height={size} viewBox="0 0 64 64" fill="none">
          <rect x={12} y={8} width={40} height={48} rx={4} fill={fill} stroke={stroke} strokeWidth={sw} />
          <circle cx={32} cy={27} r={12} stroke={stroke} strokeWidth={sw} />
          <circle cx={32} cy={27} r={4} fill={stroke} />
          <line x1={20} y1={47} x2={44} y2={47} stroke={stroke} strokeWidth={2.4} strokeLinecap="round" />
        </svg>
      );
  }
};
