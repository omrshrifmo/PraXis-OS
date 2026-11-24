import enDict from '../locales/en.json';
import arEgDict from '../locales/ar-EG.json';

export type LocaleCode = 'en' | 'ar-EG';
export type TranslationKey = keyof typeof enDict;

const DICTIONARIES: Record<LocaleCode, Record<TranslationKey, string>> = {
  en: enDict,
  'ar-EG': arEgDict,
};

export function translate(locale: LocaleCode, key: TranslationKey): string {
  const dict = DICTIONARIES[locale] ?? DICTIONARIES.en;
  return dict[key] ?? DICTIONARIES.en[key];
}

export function applyLocaleToDocument(locale: LocaleCode): void {
  if (typeof document === 'undefined') return;
  document.documentElement.setAttribute('lang', locale);
  document.documentElement.setAttribute('dir', locale === 'ar-EG' ? 'rtl' : 'ltr');
}
