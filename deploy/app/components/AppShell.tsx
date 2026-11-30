'use client';
import type { ReactNode } from 'react';
import { LazyMotion, MotionConfig, domAnimation } from 'motion/react';
import { ReviewProvider } from './review';

// Providers for the single-screen app (components/AppRoot.tsx holds the tabs, screens and tab bar).

export function AppShell({ children }: { children: ReactNode }) {
  return (
    <LazyMotion features={domAnimation} strict>
      <MotionConfig reducedMotion="user">
        <ReviewProvider>
          <div className="shell">{children}</div>
        </ReviewProvider>
      </MotionConfig>
    </LazyMotion>
  );
}

