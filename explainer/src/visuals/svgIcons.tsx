import React from 'react';

// 画像生成の枠が足りない分の手描き風アイコン（200x200）。Gemini製アイコンと同じ「濃い茶の線＋やさしい色」に合わせる
const K = '#3A3029';
const W = 7;
const s = {stroke: K, strokeWidth: W, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const};
const hi = (x: number, y: number, rx: number, ry: number, r = -30) => (
  <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="#FFFFFF" opacity={0.55} transform={`rotate(${r} ${x} ${y})`} />
);

export const SVG_ICONS: Record<string, React.ReactNode> = {
  laptop: (
    <g>
      <rect x={38} y={42} width={124} height={86} rx={10} fill="#FFF6E2" {...s} />
      <rect x={50} y={54} width={100} height={62} rx={4} fill="#2C3350" {...s} strokeWidth={4} />
      <path d="M60 70 H96 M60 84 H120 M60 98 H86" stroke="#9BE3A6" strokeWidth={6} strokeLinecap="round" />
      <path d="M20 140 H180 L168 160 H32 Z" fill="#F5C66B" {...s} />
      <path d="M86 146 H114" {...s} strokeWidth={5} />
    </g>
  ),
  mic: (
    <g>
      <rect x={72} y={24} width={56} height={92} rx={28} fill="#F7B6A8" {...s} />
      <path d="M72 64 H128 M72 82 H128" {...s} strokeWidth={4} />
      {hi(88, 46, 6, 14, 0)}
      <path d="M52 90 C52 128 148 128 148 90" fill="none" {...s} />
      <path d="M100 124 V156 M70 162 H130" {...s} />
    </g>
  ),
  clapper: (
    <g>
      <rect x={30} y={78} width={140} height={92} rx={8} fill="#FFF6E2" {...s} />
      <path d="M30 104 H170" {...s} strokeWidth={5} />
      <path d="M28 76 L162 40 L170 66 L36 102 Z" fill="#3A3448" {...s} />
      <path d="M58 70 L74 92 M90 61 L106 83 M122 52 L138 74" stroke="#FFFFFF" strokeWidth={8} />
      <path d="M50 128 H120 M50 148 H96" {...s} strokeWidth={5} />
    </g>
  ),
  speaker: (
    <g>
      <path d="M36 78 H64 L104 44 V156 L64 122 H36 Z" fill="#F5C66B" {...s} />
      <path d="M124 74 C138 88 138 112 124 126" fill="none" {...s} />
      <path d="M142 56 C168 82 168 118 142 144" fill="none" {...s} />
      {hi(78, 70, 6, 12, 40)}
    </g>
  ),
  clipboard: (
    <g>
      <rect x={42} y={34} width={116} height={146} rx={12} fill="#E9B97A" {...s} />
      <rect x={56} y={52} width={88} height={114} rx={6} fill="#FFFDF5" {...s} strokeWidth={5} />
      <rect x={76} y={22} width={48} height={26} rx={8} fill="#B9C7D9" {...s} />
      <path d="M68 80 l8 8 l14 -16 M100 80 H132 M68 112 l8 8 l14 -16 M100 112 H132 M70 144 H132" fill="none" {...s} strokeWidth={5} />
    </g>
  ),
  chart_up: (
    <g>
      <rect x={28} y={30} width={144} height={140} rx={14} fill="#FFFDF5" {...s} />
      <rect x={48} y={120} width={22} height={34} fill="#A9D8FF" {...s} strokeWidth={5} />
      <rect x={82} y={98} width={22} height={56} fill="#FFD978" {...s} strokeWidth={5} />
      <rect x={116} y={70} width={22} height={84} fill="#FF9E8A" {...s} strokeWidth={5} />
      <path d="M46 100 L86 76 L106 88 L150 50" fill="none" stroke="#E2574A" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
      <path d="M132 48 H152 V68" fill="none" stroke="#E2574A" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
    </g>
  ),
  bubbles: (
    <g>
      <path d="M24 42 Q24 28 40 28 H120 Q136 28 136 42 V90 Q136 104 120 104 H64 L40 124 L46 104 H40 Q24 104 24 90 Z" fill="#FFFDF5" {...s} />
      <path d="M78 96 Q78 84 92 84 H160 Q176 84 176 98 V136 Q176 150 160 150 H156 L162 170 L136 150 H92 Q78 150 78 136 Z" fill="#A9D8FF" {...s} />
      <circle cx={56} cy={66} r={6} fill={K} />
      <circle cx={80} cy={66} r={6} fill={K} />
      <circle cx={104} cy={66} r={6} fill={K} />
      <path d="M100 118 H154" {...s} strokeWidth={5} />
    </g>
  ),
  trophy: (
    <g>
      <path d="M62 34 H138 V82 Q138 122 100 124 Q62 122 62 82 Z" fill="#FFD25A" {...s} />
      <path d="M62 50 H36 Q34 86 64 92 M138 50 H164 Q166 86 136 92" fill="none" {...s} />
      <path d="M92 124 H108 V146 H92 Z" fill="#F5B83D" {...s} strokeWidth={5} />
      <rect x={66} y={146} width={68} height={24} rx={6} fill="#C98B4A" {...s} />
      <path d="M100 56 l7 14 l15 2 l-11 10 l3 15 l-14 -7 l-14 7 l3 -15 l-11 -10 l15 -2 Z" fill="#FFFFFF" {...s} strokeWidth={3} />
      {hi(76, 60, 6, 16, 10)}
    </g>
  ),
  magnifier: (
    <g>
      <path d="M124 124 L168 168" stroke={K} strokeWidth={26} strokeLinecap="round" />
      <path d="M124 124 L166 166" stroke="#C98B4A" strokeWidth={14} strokeLinecap="round" />
      <circle cx={86} cy={86} r={54} fill="#D8F0FF" {...s} />
      {hi(68, 66, 12, 22, 40)}
    </g>
  ),
  robot: (
    <g>
      <path d="M100 26 V44" {...s} />
      <circle cx={100} cy={22} r={9} fill="#FF9E8A" {...s} strokeWidth={5} />
      <rect x={38} y={44} width={124} height={104} rx={34} fill="#DDE9F7" {...s} />
      <rect x={56} y={66} width={88} height={56} rx={22} fill="#2C3350" {...s} strokeWidth={5} />
      <ellipse cx={82} cy={92} rx={8} ry={10} fill="#9BE3FF" />
      <ellipse cx={118} cy={92} rx={8} ry={10} fill="#9BE3FF" />
      <path d="M88 110 Q100 118 112 110" fill="none" stroke="#9BE3FF" strokeWidth={5} strokeLinecap="round" />
      <rect x={24} y={80} width={16} height={34} rx={6} fill="#F5C66B" {...s} strokeWidth={5} />
      <rect x={160} y={80} width={16} height={34} rx={6} fill="#F5C66B" {...s} strokeWidth={5} />
      <ellipse cx={64} cy={136} rx={10} ry={6} fill="#FFB3B3" opacity={0.8} />
      <ellipse cx={136} cy={136} rx={10} ry={6} fill="#FFB3B3" opacity={0.8} />
      <rect x={70} y={148} width={60} height={26} rx={10} fill="#DDE9F7" {...s} />
    </g>
  ),
  scissors: (
    <g>
      <path d="M70 120 L150 34" {...s} strokeWidth={10} />
      <path d="M130 120 L50 34" {...s} strokeWidth={10} />
      <path d="M70 120 L148 36" stroke="#D6DDE6" strokeWidth={5} strokeLinecap="round" />
      <path d="M130 120 L52 36" stroke="#D6DDE6" strokeWidth={5} strokeLinecap="round" />
      <circle cx={62} cy={146} r={26} fill="#FF9E8A" {...s} />
      <circle cx={138} cy={146} r={26} fill="#FF9E8A" {...s} />
      <circle cx={62} cy={146} r={11} fill="#FFFDF5" {...s} strokeWidth={4} />
      <circle cx={138} cy={146} r={11} fill="#FFFDF5" {...s} strokeWidth={4} />
      <circle cx={100} cy={98} r={6} fill={K} />
    </g>
  ),
  palette: (
    <g>
      <path d="M100 28 C150 28 178 62 176 100 C174 130 150 132 136 124 C120 116 112 132 120 148 C128 166 112 176 96 174 C52 170 24 140 24 100 C24 58 56 28 100 28 Z" fill="#F3DDB3" {...s} />
      <circle cx={64} cy={78} r={13} fill="#FF7F6E" {...s} strokeWidth={4} />
      <circle cx={100} cy={58} r={13} fill="#FFD25A" {...s} strokeWidth={4} />
      <circle cx={140} cy={74} r={13} fill="#5AAEF0" {...s} strokeWidth={4} />
      <circle cx={60} cy={120} r={13} fill="#5DB873" {...s} strokeWidth={4} />
    </g>
  ),
  rocket: (
    <g>
      <path d="M100 20 C136 44 146 92 132 140 H68 C54 92 64 44 100 20 Z" fill="#FFFDF5" {...s} />
      <circle cx={100} cy={78} r={18} fill="#A9D8FF" {...s} strokeWidth={5} />
      <path d="M68 112 L40 146 L70 140 Z M132 112 L160 146 L130 140 Z" fill="#FF7F6E" {...s} />
      <path d="M80 140 Q100 196 120 140 Z" fill="#FFB34D" {...s} strokeWidth={5} />
      <path d="M90 140 Q100 170 110 140 Z" fill="#FFE14D" />
      {hi(84, 54, 5, 14, 20)}
    </g>
  ),
  bulb: (
    <g>
      <path d="M100 24 C140 24 160 56 154 84 C150 104 132 114 128 134 H72 C68 114 50 104 46 84 C40 56 60 24 100 24 Z" fill="#FFE98A" {...s} />
      <path d="M86 134 V108 L100 94 L114 108 V134" fill="none" {...s} strokeWidth={5} />
      <rect x={72} y={134} width={56} height={34} rx={8} fill="#C9CED6" {...s} />
      <path d="M74 150 H126" {...s} strokeWidth={4} />
      <path d="M88 168 Q100 182 112 168" fill="#C9CED6" {...s} />
      {hi(76, 56, 8, 18, 30)}
      <path d="M20 46 l14 8 M180 46 l-14 8 M100 0 v0" {...s} strokeWidth={6} />
    </g>
  ),
  camera: (
    <g>
      <path d="M26 62 H66 L78 42 H122 L134 62 H174 V158 H26 Z" fill="#B9C7D9" {...s} />
      <circle cx={100} cy={108} r={36} fill="#2C3350" {...s} />
      <circle cx={100} cy={108} r={20} fill="#5AAEF0" />
      {hi(90, 98, 6, 9, 30)}
      <rect x={142} y={74} width={18} height={12} rx={3} fill="#FFE14D" {...s} strokeWidth={4} />
    </g>
  ),
  wand: (
    <g>
      <path d="M52 156 L118 90" stroke={K} strokeWidth={20} strokeLinecap="round" />
      <path d="M52 156 L118 90" stroke="#8C6BD8" strokeWidth={9} strokeLinecap="round" />
      <path d="M134 30 l10 22 l24 3 l-18 16 l5 24 l-21 -12 l-21 12 l5 -24 l-18 -16 l24 -3 Z" fill="#FFE14D" {...s} />
      <path d="M44 66 l4 10 l10 4 l-10 4 l-4 10 l-4 -10 l-10 -4 l10 -4 Z M170 120 l3 8 l8 3 l-8 3 l-3 8 l-3 -8 l-8 -3 l8 -3 Z" fill="#FFFFFF" {...s} strokeWidth={4} />
    </g>
  ),
  coins: (
    <g>
      <ellipse cx={86} cy={150} rx={54} ry={20} fill="#F5B83D" {...s} />
      <path d="M32 150 V128 M140 150 V128" {...s} />
      <ellipse cx={86} cy={128} rx={54} ry={20} fill="#FFD25A" {...s} />
      <path d="M32 128 V106 M140 128 V106" {...s} />
      <ellipse cx={86} cy={106} rx={54} ry={20} fill="#FFD25A" {...s} />
      <circle cx={136} cy={70} r={40} fill="#FFE07A" {...s} />
      <text x={136} y={86} textAnchor="middle" fontSize={46} fontWeight={900} fill={K} fontFamily="MPRounded">¥</text>
    </g>
  ),
  play: (
    <g>
      <circle cx={100} cy={100} r={74} fill="#FF7F6E" {...s} />
      <path d="M82 64 L142 100 L82 136 Z" fill="#FFFFFF" {...s} strokeWidth={6} />
      {hi(64, 66, 10, 20, 40)}
    </g>
  ),
  question: (
    <g>
      <circle cx={100} cy={100} r={76} fill="#A98BFF" {...s} />
      <path d="M76 80 C76 54 124 50 124 80 C124 100 100 100 100 122" fill="none" stroke="#FFFFFF" strokeWidth={16} strokeLinecap="round" />
      <circle cx={100} cy={148} r={10} fill="#FFFFFF" />
    </g>
  ),
  phone: (
    <g>
      <rect x={56} y={20} width={88} height={160} rx={18} fill="#3A3448" {...s} />
      <rect x={66} y={38} width={68} height={116} rx={6} fill="#D8F0FF" />
      <path d="M100 60 L116 96 H84 Z" fill="#FF7F6E" />
      <rect x={76} y={108} width={48} height={8} rx={4} fill="#9FB7D9" />
      <rect x={76} y={124} width={32} height={8} rx={4} fill="#9FB7D9" />
      <circle cx={100} cy={166} r={5} fill="#FFFFFF" />
    </g>
  ),
  gear: (
    <g>
      <path
        d="M90 22 h20 l4 20 l14 6 l17 -11 l14 14 l-11 17 l6 14 l20 4 v20 l-20 4 l-6 14 l11 17 l-14 14 l-17 -11 l-14 6 l-4 20 h-20 l-4 -20 l-14 -6 l-17 11 l-14 -14 l11 -17 l-6 -14 l-20 -4 v-20 l20 -4 l6 -14 l-11 -17 l14 -14 l17 11 l14 -6 Z"
        fill="#B9C7D9"
        {...s}
      />
      <circle cx={100} cy={100} r={26} fill="#FFFDF5" {...s} />
    </g>
  ),
  envelope: (
    <g>
      <rect x={24} y={48} width={152} height={108} rx={10} fill="#FFFDF5" {...s} />
      <path d="M26 54 L100 112 L174 54" fill="none" {...s} />
      <path d="M100 98 c-6 -10 -24 -6 -18 8 c4 8 18 16 18 16 c0 0 14 -8 18 -16 c6 -14 -12 -18 -18 -8 Z" fill="#FF9EC0" {...s} strokeWidth={4} />
    </g>
  ),
  clock: (
    <g>
      <circle cx={100} cy={104} r={70} fill="#FFFDF5" {...s} />
      <circle cx={100} cy={104} r={58} fill="none" stroke="#F5C66B" strokeWidth={6} />
      <path d="M100 66 V104 L126 118" fill="none" {...s} strokeWidth={9} />
      <circle cx={100} cy={104} r={7} fill={K} />
      <path d="M44 44 l20 18 M156 44 l-20 18" {...s} strokeWidth={10} />
    </g>
  ),
  warning: (
    <g>
      <path d="M100 26 L178 164 H22 Z" fill="#FFD25A" {...s} />
      <path d="M100 74 V118" stroke={K} strokeWidth={14} strokeLinecap="round" />
      <circle cx={100} cy={142} r={9} fill={K} />
    </g>
  ),
  calendar: (
    <g>
      <rect x={30} y={40} width={140} height={132} rx={14} fill="#FFFDF5" {...s} />
      <path d="M30 76 H170" {...s} />
      <path d="M30 54 Q30 40 44 40 H156 Q170 40 170 54 V76 H30 Z" fill="#FF7F6E" {...s} />
      <path d="M66 26 V54 M134 26 V54" {...s} strokeWidth={9} />
      <circle cx={68} cy={106} r={8} fill="#9FB7D9" />
      <circle cx={100} cy={106} r={8} fill="#9FB7D9" />
      <circle cx={132} cy={106} r={8} fill="#9FB7D9" />
      <circle cx={68} cy={140} r={8} fill="#9FB7D9" />
      <circle cx={100} cy={140} r={13} fill="none" stroke="#E2574A" strokeWidth={6} />
    </g>
  ),
  folder: (
    <g>
      <path d="M24 52 Q24 40 36 40 H80 L94 56 H164 Q176 56 176 68 V150 Q176 162 164 162 H36 Q24 162 24 150 Z" fill="#F5C66B" {...s} />
      <path d="M24 82 H176" {...s} strokeWidth={5} />
    </g>
  ),
  headphones: (
    <g>
      <path d="M40 116 V100 C40 58 68 34 100 34 C132 34 160 58 160 100 V116" fill="none" {...s} strokeWidth={10} />
      <rect x={28} y={106} width={38} height={64} rx={16} fill="#FF9E8A" {...s} />
      <rect x={134} y={106} width={38} height={64} rx={16} fill="#FF9E8A" {...s} />
      {hi(40, 124, 5, 12, 0)}
      {hi(146, 124, 5, 12, 0)}
    </g>
  ),
  hourglass: (
    <g>
      <path d="M46 30 H154 M46 170 H154" {...s} strokeWidth={10} />
      <path d="M60 34 C60 78 92 86 92 100 C92 114 60 122 60 166 H140 C140 122 108 114 108 100 C108 86 140 78 140 34 Z" fill="#FFFDF5" {...s} />
      <path d="M74 52 H126 C122 72 104 82 100 92 C96 82 78 72 74 52 Z" fill="#F5C66B" />
      <path d="M72 158 C76 136 92 128 100 120 C108 128 124 136 128 158 Z" fill="#F5C66B" />
      <path d="M100 98 V122" stroke="#F5C66B" strokeWidth={5} strokeDasharray="4 6" />
    </g>
  ),
  heart: (
    <g>
      <path d="M100 166 C58 136 28 110 28 76 C28 52 46 36 68 36 C84 36 94 46 100 58 C106 46 116 36 132 36 C154 36 172 52 172 76 C172 110 142 136 100 166 Z" fill="#FF8A80" {...s} />
      {hi(64, 70, 10, 18, -40)}
    </g>
  ),
  sparkle: (
    <g>
      <path d="M92 26 C98 70 108 84 150 92 C108 100 98 114 92 160 C86 114 76 100 34 92 C76 84 86 70 92 26 Z" fill="#FFE14D" {...s} />
      <path d="M152 122 C155 138 160 144 174 146 C160 149 155 154 152 170 C149 154 144 149 130 146 C144 144 149 138 152 122 Z" fill="#FFE14D" {...s} strokeWidth={5} />
      <path d="M150 30 C152 40 156 44 166 46 C156 48 152 52 150 62 C148 52 144 48 134 46 C144 44 148 40 150 30 Z" fill="#A9D8FF" {...s} strokeWidth={5} />
    </g>
  ),
};
