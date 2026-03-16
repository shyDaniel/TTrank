export const CHINESE_ASSOCIATIONS = new Set(['CHN', 'HKG', 'TPE', 'MAC']);

export const COUNTRY_COLORS: Record<string, string> = {
  CHN: '#DE2910',
  JPN: '#BC002D',
  KOR: '#003478',
  GER: '#000000',
  SWE: '#006AA7',
  FRA: '#002395',
  BRA: '#009739',
  TPE: '#000095',
  IND: '#FF9933',
  USA: '#3C3B6E',
};

export const DEFAULT_COLOR = '#6B7280';

export function getPlayerColor(country: string): string {
  return COUNTRY_COLORS[country] || DEFAULT_COLOR;
}
