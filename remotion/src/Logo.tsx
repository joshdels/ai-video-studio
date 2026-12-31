import React from "react";

/**
 * TopMapLogo — the TopMap Solutions mark drawn as SVG (scales cleanly, no PNG /
 * transparency issues). A squeegee "T": three stacked bars (dark → mid → tan)
 * over a vertical handle ending in an orange dot. Colours default to the brand
 * but can be overridden.
 */
export const TopMapLogo: React.FC<{
  size?: number;
  dark?: string;
  mid?: string;
  tan?: string;
  accent?: string;
}> = ({ size = 120, dark = "#4A3524", mid = "#6E4F37", tan = "#C9B48F", accent = "#E0892B" }) => (
  <svg width={size} height={size} viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
    <rect x="22" y="6" width="56" height="7.5" rx="3" fill={dark} />
    <rect x="14" y="15.5" width="72" height="7.5" rx="3" fill={mid} />
    <rect x="6.5" y="25" width="87" height="7.5" rx="3" fill={tan} />
    <rect x="44" y="32" width="12" height="55" rx="3" fill={dark} />
    <circle cx="50" cy="88" r="7.5" fill={accent} />
  </svg>
);
