const PERSIAN_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];

export function toPersianDigits(input: string | number): string {
  return String(input).replace(/\d/g, (d) => PERSIAN_DIGITS[Number(d)]);
}

export function formatNum(value: number, decimals = 2, usePersianDigits = true): string {
  const fixed = Number.isFinite(value) ? value.toFixed(decimals) : "0";
  return usePersianDigits ? toPersianDigits(fixed) : fixed;
}
