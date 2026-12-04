export const FONT_FAMILY = "'Segoe UI', 'Microsoft YaHei', 'PingFang SC', sans-serif";
export const MONO_FONT = "'Cascadia Code', 'Consolas', 'Courier New', monospace";
export const SERIF_FONT = "Georgia, 'STSong', 'SimSun', 'Songti SC', serif";

export type VideoThemeId = 'A' | 'B' | 'C' | 'D' | 'E';

export type VideoTheme = {
  id: VideoThemeId;
  name: string;
  bg: string;
  fadeColor: string;
  headingFont: string;
  bodyFont: string;
  ink: string;
  muted: string;
  eyebrow: string;
  primary: string;
  primaryFill: string;
  secondary: string;
  secondaryFill: string;
  lineColor: string;
  accent: string;
  trackBg: string;
  lineMuted: string;
  spokeColor: string;
  cardBg: string;
  cardBorder: string;
  cardRadius: number;
  cardShadow: string;
  pillRadius: number;
  commentBg: string;
  commentBorder: string;
  lockedBg: string;
  lockedBorder: string;
  lockedInk: string;
  badgeBg: string;
  badgeBorder: string;
  badgeText: string;
  isDark: boolean;
};

export const VIDEO_THEMES: Record<VideoThemeId, VideoTheme> = {
  A: {
    id: 'A',
    name: '复古孔版印刷 · 科学绘本风',
    bg: '#F4EFE6',
    fadeColor: '#F4EFE6',
    headingFont: SERIF_FONT,
    bodyFont: FONT_FAMILY,
    ink: '#1A1A1A',
    muted: '#57534E',
    eyebrow: '#DC4C2E',
    primary: '#1D4ED8',
    primaryFill: 'rgba(29, 78, 216, 0.13)',
    secondary: '#DC4C2E',
    secondaryFill: 'rgba(220, 76, 46, 0.13)',
    lineColor: '#1A1A1A',
    accent: '#DC4C2E',
    trackBg: 'rgba(26, 26, 26, 0.16)',
    lineMuted: 'rgba(26, 26, 26, 0.25)',
    spokeColor: 'rgba(29, 78, 216, 0.45)',
    cardBg: 'rgba(255, 255, 255, 0.45)',
    cardBorder: '1.5px solid #1A1A1A',
    cardRadius: 0,
    cardShadow: 'none',
    pillRadius: 0,
    commentBg: 'rgba(26, 26, 26, 0.04)',
    commentBorder: '1.5px solid #1A1A1A',
    lockedBg: '#DBEAFE',
    lockedBorder: '#1D4ED8',
    lockedInk: '#1E3A8A',
    badgeBg: 'rgba(220, 76, 46, 0.10)',
    badgeBorder: '1.5px solid #1A1A1A',
    badgeText: '#DC4C2E',
    isDark: false,
  },
  B: {
    id: 'B',
    name: '暖阳绘本 · 明快插画风',
    bg: '#FFF6E8',
    fadeColor: '#FFF2DF',
    headingFont: FONT_FAMILY,
    bodyFont: FONT_FAMILY,
    ink: '#1D2B4F',
    muted: '#5B6B82',
    eyebrow: '#00A6A6',
    primary: '#00A6A6',
    primaryFill: 'rgba(0, 166, 166, 0.15)',
    secondary: '#FF6B57',
    secondaryFill: 'rgba(255, 107, 87, 0.15)',
    lineColor: '#1D2B4F',
    accent: '#FFB703',
    trackBg: '#F1E6D6',
    lineMuted: '#D6C6B2',
    spokeColor: 'rgba(0, 166, 166, 0.50)',
    cardBg: '#FFFFFF',
    cardBorder: '3px solid #F8DCC0',
    cardRadius: 28,
    cardShadow: '0 14px 34px rgba(29, 43, 79, 0.07)',
    pillRadius: 999,
    commentBg: '#FFFBEB',
    commentBorder: '3px solid #FCD34D',
    lockedBg: '#CCFBF1',
    lockedBorder: '#00A6A6',
    lockedInk: '#115E59',
    badgeBg: '#FFE0B2',
    badgeBorder: '2px solid #FDBA74',
    badgeText: '#C2410C',
    isDark: false,
  },
  C: {
    id: 'C',
    name: '复古墨绿黑板 · 奶油粉笔风',
    bg: '#1E3A34',
    fadeColor: '#1E3A34',
    headingFont: FONT_FAMILY,
    bodyFont: FONT_FAMILY,
    ink: '#F7F3E8',
    muted: '#A8C6BC',
    eyebrow: '#7DD3C0',
    primary: '#7DD3C0',
    primaryFill: 'rgba(125, 211, 192, 0.12)',
    secondary: '#F6D576',
    secondaryFill: 'rgba(246, 213, 118, 0.10)',
    lineColor: '#F7F3E8',
    accent: '#F6D576',
    trackBg: 'rgba(247, 243, 232, 0.20)',
    lineMuted: 'rgba(247, 243, 232, 0.35)',
    spokeColor: 'rgba(125, 211, 192, 0.55)',
    cardBg: 'rgba(255, 255, 255, 0.04)',
    cardBorder: '2px dashed rgba(247, 243, 232, 0.32)',
    cardRadius: 10,
    cardShadow: 'none',
    pillRadius: 8,
    commentBg: 'rgba(246, 213, 118, 0.08)',
    commentBorder: '2px dashed rgba(246, 213, 118, 0.55)',
    lockedBg: 'rgba(125, 211, 192, 0.16)',
    lockedBorder: '#7DD3C0',
    lockedInk: '#F7F3E8',
    badgeBg: 'rgba(246, 213, 118, 0.14)',
    badgeBorder: '1.5px dashed rgba(246, 213, 118, 0.55)',
    badgeText: '#F6D576',
    isDark: true,
  },
  D: {
    id: 'D',
    name: '瑞士画廊 · 极简留白风',
    bg: '#F5F5F7',
    fadeColor: '#F5F5F7',
    headingFont: FONT_FAMILY,
    bodyFont: FONT_FAMILY,
    ink: '#111111',
    muted: '#6E6E73',
    eyebrow: '#86868B',
    primary: '#52525B',
    primaryFill: 'rgba(17, 17, 17, 0.05)',
    secondary: '#FF4F00',
    secondaryFill: 'rgba(255, 79, 0, 0.08)',
    lineColor: '#111111',
    accent: '#FF4F00',
    trackBg: '#D2D2D7',
    lineMuted: '#C7C7CC',
    spokeColor: 'rgba(134, 134, 139, 0.45)',
    cardBg: 'transparent',
    cardBorder: 'none',
    cardRadius: 0,
    cardShadow: 'none',
    pillRadius: 0,
    commentBg: 'transparent',
    commentBorder: 'none',
    lockedBg: '#FFFFFF',
    lockedBorder: '#111111',
    lockedInk: '#FF4F00',
    badgeBg: 'transparent',
    badgeBorder: '1px solid #111111',
    badgeText: '#111111',
    isDark: false,
  },
  E: {
    id: 'E',
    name: 'Vox · 包豪斯杂志拼贴风',
    bg: '#FAF7F2',
    fadeColor: '#FAF7F2',
    headingFont: FONT_FAMILY,
    bodyFont: FONT_FAMILY,
    ink: '#18181B',
    muted: '#3F3F46',
    eyebrow: '#18181B',
    primary: '#2563EB',
    primaryFill: 'rgba(37, 99, 235, 0.15)',
    secondary: '#EF4444',
    secondaryFill: 'rgba(239, 68, 68, 0.14)',
    lineColor: '#18181B',
    accent: '#FACC15',
    trackBg: '#FFFFFF',
    lineMuted: '#18181B',
    spokeColor: 'rgba(37, 99, 235, 0.55)',
    cardBg: '#FFFFFF',
    cardBorder: '3.5px solid #18181B',
    cardRadius: 0,
    cardShadow: '7px 7px 0px #18181B',
    pillRadius: 0,
    commentBg: '#FACC15',
    commentBorder: '3.5px solid #18181B',
    lockedBg: '#FACC15',
    lockedBorder: '#18181B',
    lockedInk: '#18181B',
    badgeBg: '#FACC15',
    badgeBorder: '3px solid #18181B',
    badgeText: '#18181B',
    isDark: false,
  },
};
