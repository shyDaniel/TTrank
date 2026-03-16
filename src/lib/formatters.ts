export function formatWinRate(rate: number): string {
  return `${(rate * 100).toFixed(1)}%`;
}

export function formatRecord(wins: number, losses: number): string {
  return `${wins}W - ${losses}L`;
}

export function formatDate(date: string): string {
  if (!date) return '';
  if (date.length === 7) {
    // YYYY-MM format
    const [y, m] = date.split('-');
    const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    return `${months[parseInt(m) - 1]} ${y}`;
  }
  // YYYY-MM-DD format
  const d = new Date(date + 'T00:00:00');
  return d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
}

export function formatRank(rank: number | null | undefined): string {
  if (!rank) return '-';
  return `#${rank}`;
}

// Country code to flag emoji
export function countryFlag(code: string): string {
  if (!code || code.length < 2) return '';
  // Map some common TT codes to ISO 2-letter for flag emoji
  const map: Record<string, string> = {
    CHN: 'CN', JPN: 'JP', KOR: 'KR', TPE: 'TW', HKG: 'HK',
    GER: 'DE', SWE: 'SE', FRA: 'FR', DEN: 'DK', SLO: 'SI',
    AUT: 'AT', CRO: 'HR', POR: 'PT', ENG: 'GB', BEL: 'BE',
    ROU: 'RO', POL: 'PL', CZE: 'CZ', ESP: 'ES', SVK: 'SK',
    HUN: 'HU', NED: 'NL', GRE: 'GR', ITA: 'IT', LUX: 'LU',
    FIN: 'FI', NOR: 'NO', SUI: 'CH', TUR: 'TR', UKR: 'UA',
    RUS: 'RU', SRB: 'RS', BLR: 'BY', BRA: 'BR', ARG: 'AR',
    CHI: 'CL', CUB: 'CU', PUR: 'PR', CAN: 'CA', COL: 'CO',
    MEX: 'MX', USA: 'US', AUS: 'AU', NZL: 'NZ', NGR: 'NG',
    EGY: 'EG', RSA: 'ZA', TUN: 'TN', ALG: 'DZ', IND: 'IN',
    SGP: 'SG', THA: 'TH', IRI: 'IR', QAT: 'QA', KSA: 'SA',
    UZB: 'UZ', KAZ: 'KZ', INA: 'ID', MAS: 'MY', PAK: 'PK',
    VIE: 'VN', PHI: 'PH', MGL: 'MN', AIN: 'UN',
  };
  const iso = map[code] || code.slice(0, 2);
  try {
    return iso.toUpperCase().split('').map(c =>
      String.fromCodePoint(0x1F1E6 + c.charCodeAt(0) - 65)
    ).join('');
  } catch {
    return code;
  }
}
