export interface WinterSnowOptions {
  /** Height of the snowfall sky above the card in CSS pixels. Default: 86. */
  height?: number;
  /** Horizontal CSS pixels per snowflake (lower = denser). Default: 12.5. */
  density?: number;
  /** RGB triplet for foreground flakes. Default: '255,255,255'. */
  nearColor?: string;
  /** RGB triplet for distant flakes. Default: '226,238,255'. */
  farColor?: string;
}

export interface WinterSnowHandle {
  resize(): void;
  destroy(): void;
}

export declare function attachWinterSnow(
  card: HTMLElement,
  options?: WinterSnowOptions,
): WinterSnowHandle;
