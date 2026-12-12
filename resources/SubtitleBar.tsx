import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { FONT_FAMILY, VIDEO_THEMES, VideoThemeId } from './theme-tokens';

export type SubtitleCue = {
  id: string;
  subtitle: string;
  startFrame: number;
  durationFrames: number;
};

type SubtitleBarProps = {
  cues: SubtitleCue[];
  themeId?: VideoThemeId;
  bottomOffset?: number;
  fontSize?: number;
};

type ThemeCaptionStyle = {
  backgroundColor: string;
  color: string;
  border: string;
  borderRadius: number;
  boxShadow: string;
  fontWeight: number;
};

const CAPTION_THEME_STYLES: Record<VideoThemeId, ThemeCaptionStyle> = {
  A: {
    backgroundColor: '#1A1A1A',
    color: '#F4EFE6',
    border: '1.5px solid #1A1A1A',
    borderRadius: 0,
    boxShadow: 'none',
    fontWeight: 700,
  },
  B: {
    backgroundColor: 'rgba(29, 43, 79, 0.92)',
    color: '#FFF9EE',
    border: '2.5px solid #F8DCC0',
    borderRadius: 999,
    boxShadow: '0 10px 26px rgba(29, 43, 79, 0.16)',
    fontWeight: 700,
  },
  C: {
    backgroundColor: 'rgba(18, 37, 33, 0.94)',
    color: '#F7F3E8',
    border: '2px dashed rgba(246, 213, 118, 0.7)',
    borderRadius: 10,
    boxShadow: 'none',
    fontWeight: 700,
  },
  D: {
    backgroundColor: '#111111',
    color: '#F5F5F7',
    border: 'none',
    borderRadius: 0,
    boxShadow: 'none',
    fontWeight: 600,
  },
  E: {
    backgroundColor: '#18181B',
    color: '#FAF7F2',
    border: '3px solid #18181B',
    borderRadius: 0,
    boxShadow: '6px 6px 0 #FACC15',
    fontWeight: 800,
  },
};

export const SubtitleBar: React.FC<SubtitleBarProps> = ({
  cues,
  themeId = 'E',
  bottomOffset = 26,
  fontSize = 28,
}) => {
  const frame = useCurrentFrame();

  const index = cues.findIndex(
    (cue, i) => cue.durationFrames > 0 && frame >= cue.startFrame &&
      frame < cue.startFrame + cue.durationFrames + 6 &&
      frame < (cues[i + 1]?.startFrame ?? Infinity),
  );
  const activeCue = cues[index];
  if (!activeCue) {
    return null;
  }

  const localFrame = frame - activeCue.startFrame;
  const previous = cues[index - 1];
  const continuous = previous && previous.startFrame + previous.durationFrames >= activeCue.startFrame;
  const entrance = continuous ? 1 : Math.min(1, (localFrame + 1) / Math.min(5, activeCue.durationFrames));
  const opacity = entrance * interpolate(localFrame,
    [activeCue.durationFrames, activeCue.durationFrames + 6], [1, 0],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const translateY = 8 * (1 - entrance);

  const theme = VIDEO_THEMES[themeId];
  const captionStyle = CAPTION_THEME_STYLES[themeId];

  return (
    <div
      style={{
        position: 'absolute',
        bottom: bottomOffset,
        left: 0,
        right: 0,
        display: 'flex',
        justifyContent: 'center',
        pointerEvents: 'none',
        zIndex: 60,
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      <div
        style={{
          maxWidth: '86%',
          padding: '11px 30px',
          backgroundColor: captionStyle.backgroundColor,
          color: captionStyle.color,
          border: captionStyle.border,
          borderRadius: captionStyle.borderRadius,
          boxShadow: captionStyle.boxShadow,
          fontFamily: theme.bodyFont || FONT_FAMILY,
          fontSize,
          fontWeight: captionStyle.fontWeight,
          lineHeight: 1.35,
          letterSpacing: '0.02em',
          textAlign: 'center',
        }}
      >
        {activeCue.subtitle}
      </div>
    </div>
  );
};
